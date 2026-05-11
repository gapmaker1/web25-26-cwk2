from __future__ import annotations

import pytest
import requests

from src.crawler import CrawlerError, WebsiteCrawler


class FakeResponse:
    def __init__(self, text: str, status_code: int = 200) -> None:
        self.text = text
        self.status_code = status_code

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


class FakeSession:
    def __init__(self, responses: dict[str, FakeResponse]) -> None:
        self.responses = responses
        self.requested_urls: list[str] = []

    def get(self, url: str, timeout: float) -> FakeResponse:
        self.requested_urls.append(url)
        return self.responses[url]


def test_crawler_follows_next_links_and_extracts_text() -> None:
    responses = {
        "https://quotes.toscrape.com/": FakeResponse(
            """
            <html><head><title>Page 1</title></head>
            <body>
              <div class="quote">The world is changed.</div>
              <li class="next"><a href="/page/2/">Next</a></li>
            </body></html>
            """
        ),
        "https://quotes.toscrape.com/page/2/": FakeResponse(
            """
            <html><head><title>Page 2</title></head>
            <body><div class="quote">Another quote.</div></body></html>
            """
        ),
    }
    session = FakeSession(responses)

    crawler = WebsiteCrawler(session=session, delay_seconds=0)
    pages = crawler.crawl()

    assert [page.url for page in pages] == [
        "https://quotes.toscrape.com/",
        "https://quotes.toscrape.com/page/2/",
    ]
    assert "The world is changed." in pages[0].text
    assert "Another quote." in pages[1].text


def test_crawler_applies_politeness_window_between_requests() -> None:
    responses = {
        "https://quotes.toscrape.com/": FakeResponse(
            '<html><body><li class="next"><a href="/page/2/">Next</a></li></body></html>'
        ),
        "https://quotes.toscrape.com/page/2/": FakeResponse("<html><body>Done</body></html>"),
    }
    slept_for: list[float] = []

    crawler = WebsiteCrawler(
        session=FakeSession(responses),
        delay_seconds=6,
        sleeper=slept_for.append,
        clock=lambda: 0.0,
    )

    crawler.crawl()

    assert slept_for == [6]


def test_crawler_rejects_external_next_links() -> None:
    responses = {
        "https://quotes.toscrape.com/": FakeResponse(
            '<html><body><li class="next"><a href="https://example.com/">Next</a></li></body></html>'
        )
    }

    crawler = WebsiteCrawler(session=FakeSession(responses), delay_seconds=0)

    with pytest.raises(CrawlerError):
        crawler.crawl()

