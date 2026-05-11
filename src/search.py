"""Search operations over a saved inverted index."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .indexer import InvertedIndex, tokenize


@dataclass(frozen=True)
class SearchResult:
    """One page returned by a search query."""

    url: str
    title: str
    score: int
    matched_terms: list[str]
    frequencies: dict[str, int]


class SearchEngine:
    """Query an inverted index.

    Multi-word queries use AND semantics: a page must contain every query term
    to be returned. Results are ranked by total matched term frequency.
    """

    def __init__(self, inverted_index: InvertedIndex) -> None:
        self.inverted_index = inverted_index

    def print_word(self, word: str) -> dict[str, Any] | None:
        terms = tokenize(word)
        if len(terms) != 1:
            raise ValueError("print command expects exactly one word")
        return self.inverted_index.index.get(terms[0])

    def find(self, query: str) -> list[SearchResult]:
        terms = list(dict.fromkeys(tokenize(query)))
        if not terms:
            raise ValueError("find command expects at least one search term")

        document_sets = []
        for term in terms:
            entry = self.inverted_index.index.get(term)
            if entry is None:
                return []
            document_sets.append(set(entry["documents"].keys()))

        matching_urls = set.intersection(*document_sets)
        results = [self._build_result(url, terms) for url in matching_urls]
        return sorted(results, key=lambda result: (-result.score, result.url))

    def _build_result(self, url: str, terms: list[str]) -> SearchResult:
        frequencies = {
            term: self.inverted_index.index[term]["documents"][url]["frequency"]
            for term in terms
        }
        page = self.inverted_index.pages.get(url, {})
        return SearchResult(
            url=url,
            title=str(page.get("title", url)),
            score=sum(frequencies.values()),
            matched_terms=terms,
            frequencies=frequencies,
        )

