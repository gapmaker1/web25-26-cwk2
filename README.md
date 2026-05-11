# XJCO3011 Coursework 2 Search Engine Tool

## Project Overview

This project implements the COMP/XJCO3011 Coursework 2 search engine tool. It crawls `https://quotes.toscrape.com/`, builds an inverted index of words found on each page, saves the index to the file system, and allows users to query the saved index from a command-line shell.

The tool follows the coursework requirements:

- Crawls the target website pages.
- Waits at least 6 seconds between successive HTTP requests.
- Builds a case-insensitive inverted index.
- Stores word statistics including frequency and word positions per page.
- Saves and loads the compiled index from `data/index.json`.
- Provides the four required commands: `build`, `load`, `print`, and `find`.

## Technology Stack

- Python 3.11+
- Requests for HTTP requests
- Beautiful Soup 4 for HTML parsing
- pytest and pytest-cov for automated testing
- JSON file storage for the compiled inverted index

## Project Structure

```text
repository-name/
  src/
    __init__.py
    crawler.py
    indexer.py
    search.py
    main.py
  tests/
    test_crawler.py
    test_indexer.py
    test_search.py
  data/
    index.json
  docs/
    report_draft.md
    video_demo_outline.md
  requirements.txt
  pytest.ini
  README.md
  submission_template.txt
```

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```bash
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Start the interactive shell:

```bash
python -m src.main
```

Then run the required commands:

```text
search> build
search> load
search> print nonsense
search> find indifference
search> find good friends
search> exit
```

You can also run a single command directly:

```bash
python -m src.main build
python -m src.main load
python -m src.main print nonsense
python -m src.main find good friends
```

## Commands

### `build`

Crawls `https://quotes.toscrape.com/`, follows pagination links, builds the inverted index, and saves it to `data/index.json`.

Example:

```text
search> build
Crawling https://quotes.toscrape.com/ ...
Respecting a 6 second politeness window between requests.
Built index: 10 pages, 858 unique words, 3466 total terms.
Saved index to .../data/index.json
```

The generated index in this project currently contains 10 pages, 858 unique words, and 3466 total terms. The exact word count may vary if the target website changes.

### `load`

Loads the compiled index from `data/index.json`.

Example:

```text
search> load
Loaded index: 10 pages, 858 unique words.
```

### `print <word>`

Prints the inverted index entry for a single word. The entry includes total frequency and each page where the word occurs, with frequency and positions.

Example:

```text
search> print nonsense
Word: nonsense
Total frequency: 1
Documents:
- https://quotes.toscrape.com/page/10/ | frequency=1 | positions=[...]
```

If the word is not present:

```text
search> print notintheindex
No index entry found for 'notintheindex'.
```

### `find <query>`

Finds pages containing every search term. Search is case-insensitive. Multi-word queries use AND semantics.

Example:

```text
search> find good friends
Found 2 page(s) for query: good friends
- https://quotes.toscrape.com/page/1/ | score=3 | good=2, friends=1 | Quotes to Scrape
```

If no page matches:

```text
search> find wordthatdoesnotexist
No pages found for query: wordthatdoesnotexist
```

## Data Source

The crawler uses the assigned coursework website:

- `https://quotes.toscrape.com/`

This site is purpose-built for web scraping practice. The crawler follows only pagination links inside the same domain and refuses to crawl external links.

## Index Format

The compiled index is saved as JSON at `data/index.json`.

Simplified structure:

```json
{
  "metadata": {
    "version": 1,
    "base_url": "https://quotes.toscrape.com/",
    "created_at": "2026-05-11T00:00:00+00:00",
    "page_count": 10,
    "vocabulary_size": 835,
    "total_terms": 3600
  },
  "pages": {
    "https://quotes.toscrape.com/": {
      "title": "Quotes to Scrape",
      "word_count": 360
    }
  },
  "index": {
    "good": {
      "total_frequency": 8,
      "documents": {
        "https://quotes.toscrape.com/": {
          "frequency": 2,
          "positions": [10, 42]
        }
      }
    }
  }
}
```

## Testing

Run the full test suite:

```bash
pytest
```

Run with explicit coverage output:

```bash
pytest --cov=src --cov-report=term-missing
```

The tests cover:

- Pagination crawling and text extraction.
- Politeness delay behaviour without real waiting.
- External URL rejection.
- Case-insensitive tokenisation.
- Frequency and position storage.
- Index save/load.
- Single-word and multi-word search.
- Empty and missing query edge cases.

## Design Rationale

The inverted index uses a dictionary keyed by normalised word. Each word maps to document postings containing frequency and positions. This gives fast lookup for `print <word>` and efficient set intersection for `find <query>`.

Multi-word search uses AND semantics because the brief asks for pages containing the words in the query. Results are ranked by total matched word frequency, which is simple, explainable, and useful for the video demonstration.

## Known Limitations

- The crawler is intentionally scoped to `quotes.toscrape.com` and follows the site's `li.next a` pagination pattern.
- The index stores positions by token order in extracted visible page text, not by HTML element location.
- Search uses exact token matching, not stemming or semantic matching.
- The required 6 second politeness window means `build` takes around one minute for the full site.

## Coursework Requirement Mapping

| Brief requirement | Implementation |
| --- | --- |
| Use Python | Python source code in `src/` |
| Crawl `https://quotes.toscrape.com/` | `WebsiteCrawler` in `src/crawler.py` |
| Respect at least 6 seconds between requests | `DEFAULT_POLITENESS_SECONDS = 6` and tested delay logic |
| Create inverted index | `InvertedIndex` in `src/indexer.py` |
| Store word statistics | Frequency and positions stored per word per page |
| Case-insensitive search | `tokenize()` uses `casefold()` |
| `build` command | `do_build()` in `src/main.py` |
| `load` command | `do_load()` in `src/main.py` |
| `print <word>` command | `do_print()` in `src/main.py` |
| `find <query>` command | `do_find()` in `src/main.py` |
| Save compiled index file | `data/index.json` |
| Tests | `tests/test_crawler.py`, `tests/test_indexer.py`, `tests/test_search.py` |
| README | This file |
| Video demonstration | See `docs/video_demo_outline.md` |
| GenAI critical evaluation | See `docs/report_draft.md` and video outline |

## References

- Requests documentation: http://docs.python-requests.org/en/master/
- Beautiful Soup documentation: https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- Target website: https://quotes.toscrape.com/
