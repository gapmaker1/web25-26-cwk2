"""Command-line interface for the coursework search tool."""

from __future__ import annotations

import cmd
from pathlib import Path
import shlex
import sys

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from src.crawler import CrawlerError, WebsiteCrawler
    from src.indexer import InvertedIndex, load_index, save_index
    from src.search import SearchEngine
else:
    from .crawler import CrawlerError, WebsiteCrawler
    from .indexer import InvertedIndex, load_index, save_index
    from .search import SearchEngine


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INDEX_PATH = PROJECT_ROOT / "data" / "index.json"


class SearchToolShell(cmd.Cmd):
    intro = "Coursework search tool. Type help or ? to list commands."
    prompt = "search> "

    def __init__(self, index_path: Path = DEFAULT_INDEX_PATH) -> None:
        super().__init__()
        self.index_path = index_path
        self.index: InvertedIndex | None = None

    def do_build(self, arg: str) -> None:
        """build: crawl the website, build the index, and save it."""

        if arg.strip():
            print("Usage: build")
            return

        try:
            crawler = WebsiteCrawler()
            print("Crawling https://quotes.toscrape.com/ ...")
            print("Respecting a 6 second politeness window between requests.")
            pages = crawler.crawl()
            self.index = InvertedIndex.from_pages(pages)
            save_index(self.index, self.index_path)
            metadata = self.index.to_dict()["metadata"]
            print(
                "Built index: "
                f"{metadata['page_count']} pages, "
                f"{metadata['vocabulary_size']} unique words, "
                f"{metadata['total_terms']} total terms."
            )
            print(f"Saved index to {self.index_path}")
        except (CrawlerError, OSError, ValueError) as exc:
            print(f"Error: {exc}")

    def do_load(self, arg: str) -> None:
        """load: load the saved index from the file system."""

        if arg.strip():
            print("Usage: load")
            return

        try:
            self.index = load_index(self.index_path)
            metadata = self.index.to_dict()["metadata"]
            print(
                "Loaded index: "
                f"{metadata['page_count']} pages, "
                f"{metadata['vocabulary_size']} unique words."
            )
        except (OSError, ValueError) as exc:
            print(f"Error: {exc}")

    def do_print(self, arg: str) -> None:
        """print <word>: print the inverted index entry for one word."""

        word = arg.strip()
        if not word:
            print("Usage: print <word>")
            return

        engine = self._engine_or_none()
        if engine is None:
            return

        try:
            entry = engine.print_word(word)
        except ValueError as exc:
            print(f"Error: {exc}")
            return

        normalised_word = word.casefold()
        if entry is None:
            print(f"No index entry found for '{normalised_word}'.")
            return

        print(f"Word: {normalised_word}")
        print(f"Total frequency: {entry['total_frequency']}")
        print("Documents:")
        for url, posting in sorted(entry["documents"].items()):
            print(
                f"- {url} | frequency={posting['frequency']} "
                f"| positions={posting['positions']}"
            )

    def do_find(self, arg: str) -> None:
        """find <query>: find pages containing every query term."""

        query = arg.strip()
        if not query:
            print("Usage: find <word> [more words]")
            return

        engine = self._engine_or_none()
        if engine is None:
            return

        try:
            results = engine.find(query)
        except ValueError as exc:
            print(f"Error: {exc}")
            return

        if not results:
            print(f"No pages found for query: {query}")
            return

        print(f"Found {len(results)} page(s) for query: {query}")
        for result in results:
            frequencies = ", ".join(
                f"{term}={frequency}"
                for term, frequency in result.frequencies.items()
            )
            print(
                f"- {result.url} | score={result.score} "
                f"| {frequencies} | {result.title}"
            )

    def do_exit(self, arg: str) -> bool:
        """exit: leave the command shell."""

        return True

    def do_quit(self, arg: str) -> bool:
        """quit: leave the command shell."""

        return True

    def do_EOF(self, arg: str) -> bool:
        """Handle Ctrl+D/Ctrl+Z."""

        print()
        return True

    def emptyline(self) -> None:
        return None

    def default(self, line: str) -> None:
        print(f"Unknown command: {line}")
        print("Available commands: build, load, print <word>, find <query>, exit")

    def _engine_or_none(self) -> SearchEngine | None:
        if self.index is None:
            print("No index loaded. Run build or load first.")
            return None
        return SearchEngine(self.index)


def run_single_command(arguments: list[str]) -> int:
    shell = SearchToolShell()
    command = arguments[0]
    arg = " ".join(arguments[1:])

    if command in {"print", "find"} and shell.index is None:
        try:
            shell.index = load_index(shell.index_path)
        except (OSError, ValueError) as exc:
            print(f"Error: could not load index before {command}: {exc}")
            return 1

    if command == "build":
        shell.do_build(arg)
    elif command == "load":
        shell.do_load(arg)
    elif command == "print":
        shell.do_print(arg)
    elif command == "find":
        shell.do_find(arg)
    else:
        print("Usage: python -m src.main [build|load|print <word>|find <query>]")
        return 1

    return 0


def main() -> int:
    if len(sys.argv) > 1:
        return run_single_command(sys.argv[1:])

    try:
        SearchToolShell().cmdloop()
    except KeyboardInterrupt:
        print("\nInterrupted. Exiting search tool.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
