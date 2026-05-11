"""Website crawler for the coursework search engine.

The crawler is intentionally focused on the assigned target website:
https://quotes.toscrape.com/. It follows the site's pagination links and
extracts visible text from each page for indexing.
"""

from __future__ import annotations

from dataclasses import dataclass
from time import monotonic, sleep
from typing import Callable, Iterable
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


DEFAULT_BASE_URL = "https://quotes.toscrape.com/"
DEFAULT_TIMEOUT_SECONDS = 10
DEFAULT_POLITENESS_SECONDS = 6


class CrawlerError(RuntimeError):
    """Raised when the crawler cannot retrieve or parse the target site."""


@dataclass(frozen=True)
class CrawledPage:
    """Text and metadata extracted from a crawled page."""

    url: str
    title: str
    text: str


class WebsiteCrawler:
    """Crawl paginated pages from quotes.toscrape.com.

    Parameters allow tests to inject fake sessions, clocks, and sleep functions
    so that the politeness behaviour can be tested without waiting.
    """

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        delay_seconds: float = DEFAULT_POLITENESS_SECONDS,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        session: requests.Session | None = None,
        sleeper: Callable[[float], None] = sleep,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        self.base_url = self._normalise_url(base_url)
        self.delay_seconds = delay_seconds
        self.timeout_seconds = timeout_seconds
        self.session = session or requests.Session()
        self.sleeper = sleeper
        self.clock = clock
        self._last_request_at: float | None = None
        self._allowed_netloc = urlparse(self.base_url).netloc

    def crawl(self, max_pages: int | None = None) -> list[CrawledPage]:
        """Crawl all paginated pages from the target site.

        Args:
            max_pages: Optional safety limit used mainly for manual debugging.

        Returns:
            A list of crawled pages in visit order.
        """

        pages: list[CrawledPage] = []
        visited: set[str] = set()
        next_url: str | None = self.base_url

        while next_url:
            if next_url in visited:
                raise CrawlerError(f"Pagination loop detected at {next_url}")
            if max_pages is not None and len(pages) >= max_pages:
                break

            visited.add(next_url)
            html = self._fetch(next_url)
            page, next_url = self._parse_page(next_url, html)
            pages.append(page)

        return pages

    def _fetch(self, url: str) -> str:
        self._ensure_allowed_url(url)
        self._respect_politeness_window()

        try:
            response = self.session.get(url, timeout=self.timeout_seconds)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise CrawlerError(f"Failed to fetch {url}: {exc}") from exc

        return response.text

    def _respect_politeness_window(self) -> None:
        now = self.clock()
        if self._last_request_at is not None:
            elapsed = now - self._last_request_at
            wait_for = self.delay_seconds - elapsed
            if wait_for > 0:
                self.sleeper(wait_for)
                now = self.clock()

        self._last_request_at = now

    def _parse_page(self, url: str, html: str) -> tuple[CrawledPage, str | None]:
        soup = BeautifulSoup(html, "html.parser")
        title = self._extract_title(soup, url)
        text = self._extract_visible_text(soup)

        next_link = soup.select_one("li.next a[href]")
        next_url = None
        if next_link is not None:
            next_url = self._normalise_url(urljoin(url, next_link["href"]))
            self._ensure_allowed_url(next_url)

        return CrawledPage(url=url, title=title, text=text), next_url

    @staticmethod
    def _extract_title(soup: BeautifulSoup, fallback_url: str) -> str:
        if soup.title and soup.title.string:
            return soup.title.string.strip()

        heading = soup.find(["h1", "h2"])
        if heading:
            heading_text = heading.get_text(" ", strip=True)
            if heading_text:
                return heading_text

        return fallback_url

    @staticmethod
    def _extract_visible_text(soup: BeautifulSoup) -> str:
        for element in soup(["script", "style", "noscript"]):
            element.decompose()
        return soup.get_text(" ", strip=True)

    def _ensure_allowed_url(self, url: str) -> None:
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"}:
            raise CrawlerError(f"Unsupported URL scheme in {url}")
        if parsed.netloc != self._allowed_netloc:
            raise CrawlerError(f"Refusing to crawl URL outside target site: {url}")

    @staticmethod
    def _normalise_url(url: str) -> str:
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            raise CrawlerError(f"Invalid URL: {url}")
        normalised = parsed._replace(fragment="")
        return normalised.geturl()


def crawl_site(base_url: str = DEFAULT_BASE_URL) -> list[CrawledPage]:
    """Convenience wrapper used by simple scripts."""

    return WebsiteCrawler(base_url=base_url).crawl()


def page_urls(pages: Iterable[CrawledPage]) -> list[str]:
    """Return page URLs in crawl order."""

    return [page.url for page in pages]

