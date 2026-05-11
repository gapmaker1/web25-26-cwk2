# Report Draft / Design Notes

The coursework brief does not require a separate written report. This document is provided as supporting notes for the README and 5-minute video demonstration.

## Introduction

This project implements a small search engine tool for `https://quotes.toscrape.com/`. The aim is to demonstrate the core search engine pipeline: crawling web pages, extracting text, building an inverted index, saving and loading the index, and querying the index from a command-line interface.

## System Design

The system is split into four modules:

- `crawler.py` retrieves pages and extracts visible text.
- `indexer.py` tokenises page text and builds the inverted index.
- `search.py` performs lookup and multi-word search.
- `main.py` provides the command-line shell.

The inverted index is stored as a dictionary where each normalised word maps to postings. A posting records the pages where the word appears, the word frequency in that page, and the token positions.

## Implementation

The crawler starts at `https://quotes.toscrape.com/` and follows the `li.next a` pagination link until no next page exists. It rejects URLs outside the target domain. A politeness window is enforced before each request after the first request.

The indexer uses a regular expression tokenizer and `casefold()` to make matching case-insensitive. Each page is represented by its URL, title, and extracted text. The final index is written to `data/index.json`.

## Web Services / API Design

The coursework requires a command-line interface rather than a REST API. The CLI exposes the four required commands:

- `build`: crawl, index, and save.
- `load`: load the saved index.
- `print <word>`: display the inverted index entry for one word.
- `find <query>`: return pages containing every query term.

## Web Data Handling

HTML is retrieved with Requests and parsed with Beautiful Soup. Script, style, and noscript elements are removed before visible text is extracted. The generated JSON index is the stored web data artefact required for submission.

## Testing

The test suite uses fake HTTP sessions so crawler behaviour can be tested without making real network requests. Tests cover pagination, politeness delay, URL safety, tokenisation, index statistics, storage, loading, and search edge cases.

## Evaluation

The implementation satisfies the main functional requirements and keeps the design simple enough to explain in a 5-minute demonstration. The index supports fast single-word lookup and efficient multi-word search through set intersection.

## Limitations

The search tool does not implement stemming, fuzzy matching, phrase proximity, or TF-IDF ranking. These would be possible extensions, but they are not required by the brief. The crawler is deliberately scoped to the assigned website.

## GenAI Reflection Draft

GenAI was used as a development assistant to help structure the project, review the coursework requirements, and generate first-pass code and documentation. Its useful contributions included suggesting a modular structure, identifying edge cases for tests, and helping phrase README instructions.

The generated suggestions still required review. In particular, the coursework brief required a command-line tool rather than a general web application, so the implementation had to stay focused on `build`, `load`, `print`, and `find`. The code also needed manual checking to ensure the 6 second politeness window was enforced and that tests did not depend on live network access.

Using GenAI made the initial implementation faster, but understanding the final code remains essential. The most important learning point is that AI-generated code should be treated as a draft: each data structure, dependency, and edge case must be checked against the coursework specification.

## Conclusion

The project demonstrates the basic mechanics of a search engine using web crawling, HTML parsing, inverted indexing, persistent storage, and query processing. It is organised for clear demonstration, testing, and coursework submission.

## References

- Requests documentation: http://docs.python-requests.org/en/master/
- Beautiful Soup documentation: https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- Quotes to Scrape: https://quotes.toscrape.com/

