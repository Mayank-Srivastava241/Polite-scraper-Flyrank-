import re
from datetime import datetime, timezone

from bs4 import BeautifulSoup


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def parse_price(text: str) -> float:
    # Extract the numeric price, ignoring currency symbols and encoding artefacts.
    match = re.search(r"\d+(?:\.\d{1,2})?", text.replace(",", ""))

    if not match:
        raise ValueError(f"Cannot parse price: {text!r}")

    return float(match.group())


def extract_description(soup):
    heading = soup.select_one("#product_description")
    paragraph = heading.find_next("p") if heading else None
    text = paragraph.get_text(" ", strip=True) if paragraph else ""
    return text or None


def extract_raw_record(html: str, product_url: str, source_page: str):
    soup = BeautifulSoup(html, "html.parser")
    product = soup.select_one(".product_main")
    if product is None:
        raise ValueError("Missing .product_main")

    title = product.select_one("h1")
    price = product.select_one(".price_color")
    availability = product.select_one(".availability")
    rating = product.select_one(".star-rating")

    rating_text = ""
    if rating:
        for word in ("One", "Two", "Three", "Four", "Five"):
            if word in rating.get("class", []):
                rating_text = word
                break

    price_text = price.get_text(" ", strip=True) if price else ""
    return {
        "title": title.get_text(" ", strip=True) if title else "",
        "product_url": product_url,
        "price_text": price_text,
        "availability_text": availability.get_text(" ", strip=True) if availability else "",
        "rating_text": rating_text,
        "description": extract_description(soup),
        "source_page": source_page,
        "fetched_at": utc_now(),
    }
