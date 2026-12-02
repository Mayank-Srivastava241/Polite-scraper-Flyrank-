import json
import time

from pydantic import ValidationError

from .config import DETAIL_CACHE, OUTPUT
from .crawler import discover_books
from .extractor import extract_raw_record, parse_price, utc_now
from .fetcher import Fetcher
from .models import Book


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    started = utc_now()
    clock = time.monotonic()
    fetcher = Fetcher()
    raw_records, valid_records, errors = [], [], []
    failed_pages = 0

    try:
        products, pages = discover_books(fetcher)
    except Exception as exc:
        products, pages = [], 0
        errors.append({"stage": "catalogue", "url": None, "error": str(exc), "timestamp": utc_now()})
        failed_pages += 1

    print(f"catalogue_pages={pages}")
    print(f"discovered={len(products)}")

    for index, item in enumerate(products, 1):
        url = item["product_url"]
        try:
            html, _ = fetcher.get(url, DETAIL_CACHE)
            raw = extract_raw_record(html, url, item["source_page"])
            raw_records.append(raw)
            normalized = {**raw, "price_gbp": parse_price(raw["price_text"])}
            try:
                book = Book.model_validate(normalized)
                valid_records.append(book.model_dump())
                print(f"[{index}/{len(products)}] OK: {book.title}")
            except ValidationError as exc:
                errors.append({"stage": "validation", "url": url, "error": exc.errors(include_url=False), "timestamp": utc_now()})
        except Exception as exc:
            failed_pages += 1
            errors.append({"stage": "detail", "url": url, "error": str(exc), "timestamp": utc_now()})
            print(f"[{index}/{len(products)}] FAILED: {url} — {exc}")

    duration = round(time.monotonic() - clock, 2)
    write_json(OUTPUT / "raw_books.json", raw_records)
    write_json(OUTPUT / "books.json", valid_records)
    write_json(OUTPUT / "errors.json", errors)

    report = {
        "started_at": started,
        "finished_at": utc_now(),
        "duration_seconds": duration,
        "catalogue_pages": pages,
        "discovered": len(products),
        "unique_urls": len({x["product_url"] for x in products}),
        "raw_records": len(raw_records),
        "valid_records": len(valid_records),
        "invalid_records": sum(e["stage"] == "validation" for e in errors),
        "failed_pages": failed_pages,
        "cache_hits": fetcher.cache_hits,
        "live_fetches": fetcher.live_fetches,
        "failed_fetches": fetcher.failed_fetches,
    }
    write_json(OUTPUT / "run-report.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
