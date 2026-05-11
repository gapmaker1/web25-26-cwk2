from __future__ import annotations

from src.crawler import CrawledPage
from src.indexer import InvertedIndex, load_index, save_index, tokenize


def test_tokenize_is_case_insensitive_and_ignores_punctuation() -> None:
    assert tokenize("Good, good FRIENDS!") == ["good", "good", "friends"]


def test_inverted_index_stores_frequency_and_positions() -> None:
    pages = [
        CrawledPage(
            url="https://quotes.toscrape.com/",
            title="Page 1",
            text="Good friends are good.",
        ),
        CrawledPage(
            url="https://quotes.toscrape.com/page/2/",
            title="Page 2",
            text="Friends stay.",
        ),
    ]

    index = InvertedIndex.from_pages(pages)
    good_entry = index.index["good"]
    friends_entry = index.index["friends"]

    assert good_entry["total_frequency"] == 2
    assert good_entry["documents"]["https://quotes.toscrape.com/"] == {
        "frequency": 2,
        "positions": [0, 3],
    }
    assert friends_entry["total_frequency"] == 2
    assert set(friends_entry["documents"]) == {
        "https://quotes.toscrape.com/",
        "https://quotes.toscrape.com/page/2/",
    }


def test_index_can_be_saved_and_loaded(tmp_path) -> None:
    pages = [CrawledPage(url="https://quotes.toscrape.com/", title="Home", text="Alpha beta")]
    index = InvertedIndex.from_pages(pages)
    path = tmp_path / "index.json"

    save_index(index, path)
    loaded = load_index(path)

    assert loaded.index["alpha"]["documents"]["https://quotes.toscrape.com/"]["positions"] == [0]
    assert loaded.pages["https://quotes.toscrape.com/"]["title"] == "Home"

