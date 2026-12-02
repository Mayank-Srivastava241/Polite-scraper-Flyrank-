from bs4 import BeautifulSoup

from src.crawler import canonical_product_url
from src.extractor import extract_description, parse_price


def test_price_normalization():
    assert parse_price("£51.77") == 51.77


def test_relative_url():
    assert canonical_product_url(
        "a-light-in-the-attic_1000/index.html",
        "https://books.toscrape.com/catalogue/page-1.html",
    ) == "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"


def test_catalogue_prefixed_url():
    assert canonical_product_url(
        "catalogue/a-light-in-the-attic_1000/index.html",
        "https://books.toscrape.com/catalogue/page-1.html",
    ) == "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"


def test_reject_external_url():
    assert canonical_product_url("https://example.com/x/index.html", "https://books.toscrape.com/catalogue/page-1.html") is None


def test_missing_description():
    soup = BeautifulSoup("<html><body></body></html>", "html.parser")
    assert extract_description(soup) is None
