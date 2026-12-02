from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from .config import BASE_URL, CATALOGUE_CACHE, MAX_PAGES, START_URL
from .fetcher import Fetcher


def canonical_product_url(href: str, page_url: str):
    if not href:
        return None
    absolute = urljoin(page_url, href)
    parsed = urlparse(absolute)
    if parsed.scheme != "https" or parsed.netloc != "books.toscrape.com":
        return None
    if not parsed.path.startswith("/catalogue/") or not parsed.path.endswith("/index.html"):
        return None
    return BASE_URL.rstrip("/") + parsed.path


def discover_books(fetcher: Fetcher):
    page_url = START_URL
    seen_pages = set()
    seen_products = set()
    products = []
    pages_visited = 0

    while page_url and page_url not in seen_pages and pages_visited < MAX_PAGES:
        seen_pages.add(page_url)
        html, _ = fetcher.get(page_url, CATALOGUE_CACHE)
        soup = BeautifulSoup(html, "html.parser")
        pages_visited += 1

        for anchor in soup.select("article.product_pod h3 a"):
            product_url = canonical_product_url(anchor.get("href", ""), page_url)
            if product_url and product_url not in seen_products:
                seen_products.add(product_url)
                products.append({"product_url": product_url, "source_page": page_url})

        next_link = soup.select_one("li.next a")
        page_url = urljoin(page_url, next_link["href"]) if next_link and next_link.get("href") else ""

    return products, pages_visited
