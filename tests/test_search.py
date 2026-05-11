from __future__ import annotations

import pytest

from src.crawler import CrawledPage
from src.indexer import InvertedIndex
from src.search import SearchEngine


def make_engine() -> SearchEngine:
    pages = [
        CrawledPage(
            url="https://quotes.toscrape.com/",
            title="Home",
            text="Good friends and good books.",
        ),
        CrawledPage(
            url="https://quotes.toscrape.com/page/2/",
            title="Page 2",
            text="Friends make life better.",
        ),
    ]
    return SearchEngine(InvertedIndex.from_pages(pages))


def test_print_word_returns_postings_for_one_word() -> None:
    entry = make_engine().print_word("GOOD")

    assert entry is not None
    assert entry["total_frequency"] == 2
    assert entry["documents"]["https://quotes.toscrape.com/"]["positions"] == [0, 3]


def test_find_single_word_returns_all_matching_pages_ranked() -> None:
    results = make_engine().find("friends")

    assert [result.url for result in results] == [
        "https://quotes.toscrape.com/",
        "https://quotes.toscrape.com/page/2/",
    ]


def test_find_multi_word_query_uses_and_semantics() -> None:
    results = make_engine().find("good friends")

    assert len(results) == 1
    assert results[0].url == "https://quotes.toscrape.com/"
    assert results[0].frequencies == {"good": 2, "friends": 1}


def test_find_handles_missing_and_empty_queries() -> None:
    assert make_engine().find("notintheindex") == []

    with pytest.raises(ValueError):
        make_engine().find("")

