from __future__ import annotations

from pathlib import Path

from src.crawler import CrawledPage
from src import main


class FakeCrawler:
    def crawl(self):
        return [
            CrawledPage(
                url="https://quotes.toscrape.com/",
                title="Home",
                text="Good friends good books",
            )
        ]


def test_shell_build_load_print_and_find(tmp_path, monkeypatch, capsys) -> None:
    index_path = tmp_path / "index.json"
    monkeypatch.setattr(main, "WebsiteCrawler", lambda: FakeCrawler())

    shell = main.SearchToolShell(index_path=index_path)
    shell.do_build("")
    build_output = capsys.readouterr().out

    assert index_path.exists()
    assert "Built index: 1 pages" in build_output

    shell.index = None
    shell.do_load("")
    load_output = capsys.readouterr().out

    assert "Loaded index: 1 pages" in load_output

    shell.do_print("GOOD")
    print_output = capsys.readouterr().out

    assert "Word: good" in print_output
    assert "Total frequency: 2" in print_output

    shell.do_find("good friends")
    find_output = capsys.readouterr().out

    assert "Found 1 page(s)" in find_output
    assert "good=2, friends=1" in find_output


def test_shell_validates_command_arguments(capsys) -> None:
    shell = main.SearchToolShell(index_path=Path("missing.json"))

    shell.do_build("extra")
    shell.do_load("extra")
    shell.do_print("")
    shell.do_find("")
    shell.default("unknown")
    output = capsys.readouterr().out

    assert "Usage: build" in output
    assert "Usage: load" in output
    assert "Usage: print <word>" in output
    assert "Usage: find <word> [more words]" in output
    assert "Unknown command: unknown" in output


def test_shell_requires_loaded_index_before_print_or_find(capsys) -> None:
    shell = main.SearchToolShell(index_path=Path("missing.json"))

    shell.do_print("good")
    shell.do_find("good")
    output = capsys.readouterr().out

    assert output.count("No index loaded. Run build or load first.") == 2


def test_shell_handles_missing_search_results(tmp_path, monkeypatch, capsys) -> None:
    index_path = tmp_path / "index.json"
    monkeypatch.setattr(main, "WebsiteCrawler", lambda: FakeCrawler())

    shell = main.SearchToolShell(index_path=index_path)
    shell.do_build("")
    capsys.readouterr()

    shell.do_print("missing")
    shell.do_find("missing")
    output = capsys.readouterr().out

    assert "No index entry found for 'missing'." in output
    assert "No pages found for query: missing" in output


def test_exit_commands_return_true() -> None:
    shell = main.SearchToolShell()

    assert shell.do_exit("") is True
    assert shell.do_quit("") is True
    assert shell.do_EOF("") is True


def test_run_single_command_rejects_unknown_command(capsys) -> None:
    exit_code = main.run_single_command(["unknown"])
    output = capsys.readouterr().out

    assert exit_code == 1
    assert "Usage: python -m src.main" in output


def test_main_handles_keyboard_interrupt(monkeypatch, capsys) -> None:
    class InterruptingShell:
        def cmdloop(self) -> None:
            raise KeyboardInterrupt

    monkeypatch.setattr(main.sys, "argv", ["prog"])
    monkeypatch.setattr(main, "SearchToolShell", InterruptingShell)

    assert main.main() == 0
    assert "Interrupted. Exiting search tool." in capsys.readouterr().out
