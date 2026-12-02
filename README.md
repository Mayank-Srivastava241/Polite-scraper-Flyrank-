# The Polite Scraper — Python

A polite scraper for the Books to Scrape practice sandbox. It follows the first three catalogue pages, discovers book links from HTML, visits each detail page, extracts fields, normalizes price, validates with Pydantic, caches HTML and writes JSON reports.

## Target classification
- Target: https://books.toscrape.com/
- Scope: first three catalogue pages only.
- Data: title, product URL, displayed price, numeric GBP price, availability, rating, description, source catalogue page and fetch timestamp.
- Before running, check https://books.toscrape.com/robots.txt and record the actual result here. A missing robots file is not permission to scrape other sites.
- This project is intended only for the Books to Scrape practice sandbox. I will not reuse this code elsewhere without checking that site's rules and terms first.

## Setup
With uv:
```bash
uv sync
```
Or:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run
From this folder:
```bash
uv run python -m src.main
```
Or with the virtual environment activated:
```bash
python -m src.main
```

The first run downloads and caches pages. Later runs use the cache. Delete `cache/` to fetch fresh HTML.

## Output
- `output/books.json`: validated records
- `output/raw_books.json`: extracted raw records
- `output/errors.json`: failed pages and validation errors
- `output/run-report.json`: counts, cache hits, failures and duration

## Politeness
Identifying User-Agent, request timeout, at least 0.5 seconds between live requests, cache-first development, HTTP status checks, and one retry for transient timeouts/server errors. 403 and 404 are not retried.

## Tests
```bash
uv run pytest
```

## Limitation
The scraper relies on the site's current HTML structure and CSS selectors. If the markup changes, selectors may need updating.

## Suggested commits
1. Stage 0: classify target
2. Stage 1: fetch and cache
3. Stage 2: discover catalogue pages
4. Stage 3: extract details
5. Stage 4: validate normalized records
6. Stage 5: handle failures and report
7. Stage 6: document and publish
