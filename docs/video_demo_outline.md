# 5-Minute Video Demonstration Outline

The brief says the video is the primary assessment component and must be no longer than 5 minutes.

## 0:00-2:00 Live Demonstration

Show the terminal and run:

```text
python -m src.main
search> build
search> load
search> print nonsense
search> find indifference
search> find good friends
search> find
search> find wordthatdoesnotexist
search> exit
```

Mention that `build` takes about one minute because the tool waits at least 6 seconds between requests.

## 2:00-3:30 Code Walkthrough and Design Decisions

Show:

- `src/crawler.py`: Requests, Beautiful Soup, pagination, domain safety, politeness window.
- `src/indexer.py`: tokenisation, case-insensitive words, frequency and positions.
- `src/search.py`: `print_word`, `find`, AND semantics for multi-word queries.
- `src/main.py`: required CLI commands.

Explain that a dictionary-based inverted index gives direct lookup for one word and efficient intersection for multi-word queries.

## 3:30-4:00 Testing Demonstration

Run:

```text
pytest
```

Explain that tests use fake HTTP responses so they are reliable and do not hit the live website. Mention crawler, indexer, search, storage, and edge case coverage.

## 4:00-4:30 Version Control

Show:

```text
git log --oneline --decorate --graph
```

Explain that commits should show incremental development, such as crawler first, then indexer, then search CLI, then tests and documentation.

## 4:30-5:00 GenAI Critical Evaluation

Discuss specific examples:

- GenAI helped identify a clean module split and draft tests.
- The brief had to be checked carefully because it asks for a CLI, not a REST API.
- AI suggestions required verification for correctness, especially the 6 second politeness window and the inverted index data format.
- Using AI saved time, but final understanding and debugging were still necessary.

End by stating that GenAI use is declared and that you can explain the final implementation.

