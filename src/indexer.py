"""Inverted index construction and storage."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from typing import Any

from .crawler import CrawledPage, DEFAULT_BASE_URL


TOKEN_PATTERN = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?")
INDEX_VERSION = 1


@dataclass(frozen=True)
class Posting:
    """Word statistics for one page."""

    frequency: int
    positions: list[int]


def tokenize(text: str) -> list[str]:
    """Tokenize text into case-insensitive words."""

    return [match.group(0).casefold() for match in TOKEN_PATTERN.finditer(text)]


class InvertedIndex:
    """Build and store a word-to-page inverted index."""

    def __init__(self, base_url: str = DEFAULT_BASE_URL) -> None:
        self.base_url = base_url
        self.pages: dict[str, dict[str, Any]] = {}
        self.index: dict[str, dict[str, Any]] = {}
        self.total_terms = 0

    @classmethod
    def from_pages(
        cls, pages: list[CrawledPage], base_url: str = DEFAULT_BASE_URL
    ) -> "InvertedIndex":
        inverted_index = cls(base_url=base_url)
        for page in pages:
            inverted_index.add_page(page)
        return inverted_index

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "InvertedIndex":
        metadata = data.get("metadata", {})
        inverted_index = cls(base_url=metadata.get("base_url", DEFAULT_BASE_URL))
        inverted_index.pages = data.get("pages", {})
        inverted_index.index = data.get("index", {})
        inverted_index.total_terms = int(metadata.get("total_terms", 0))
        return inverted_index

    def add_page(self, page: CrawledPage) -> None:
        tokens = tokenize(page.text)
        self.pages[page.url] = {
            "title": page.title,
            "word_count": len(tokens),
        }
        self.total_terms += len(tokens)

        page_positions: dict[str, list[int]] = {}
        for position, token in enumerate(tokens):
            page_positions.setdefault(token, []).append(position)

        for token, positions in page_positions.items():
            entry = self.index.setdefault(
                token,
                {
                    "total_frequency": 0,
                    "documents": {},
                },
            )
            entry["total_frequency"] += len(positions)
            entry["documents"][page.url] = asdict(
                Posting(frequency=len(positions), positions=positions)
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "metadata": {
                "version": INDEX_VERSION,
                "base_url": self.base_url,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "page_count": len(self.pages),
                "vocabulary_size": len(self.index),
                "total_terms": self.total_terms,
            },
            "pages": self.pages,
            "index": self.index,
        }


def save_index(index: InvertedIndex, path: str | Path) -> None:
    """Persist an index as readable JSON."""

    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(index.to_dict(), file, ensure_ascii=True, indent=2)


def load_index(path: str | Path) -> InvertedIndex:
    """Load a previously saved JSON index."""

    input_path = Path(path)
    if not input_path.exists():
        raise FileNotFoundError(f"Index file does not exist: {input_path}")

    with input_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict) or "index" not in data or "pages" not in data:
        raise ValueError(f"Invalid index file format: {input_path}")

    return InvertedIndex.from_dict(data)

