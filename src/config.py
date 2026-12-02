from pathlib import Path

BASE_URL = "https://books.toscrape.com/"
START_URL = BASE_URL + "catalogue/page-1.html"
MAX_PAGES = 3
TIMEOUT = 15
DELAY = 0.5
USER_AGENT = "MayankPoliteScraper/1.0 (educational Books to Scrape project)"

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "cache"
CATALOGUE_CACHE = CACHE / "catalogue"
DETAIL_CACHE = CACHE / "details"
OUTPUT = ROOT / "output"

for folder in (CATALOGUE_CACHE, DETAIL_CACHE, OUTPUT):
    folder.mkdir(parents=True, exist_ok=True)
