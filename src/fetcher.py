import hashlib
import time
from pathlib import Path

import requests

from .config import DELAY, TIMEOUT, USER_AGENT


class FetchError(Exception):
    pass


class Fetcher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})
        self.cache_hits = 0
        self.live_fetches = 0
        self.failed_fetches = 0

    def get(self, url: str, cache_dir: Path):
        cache_dir.mkdir(parents=True, exist_ok=True)
        key = hashlib.sha256(url.encode("utf-8")).hexdigest()
        cached_file = cache_dir / f"{key}.html"

        if cached_file.exists():
            self.cache_hits += 1
            return cached_file.read_text(encoding="utf-8"), "cache"

        last_error = None
        for attempt in range(2):
            try:
                response = self.session.get(url, timeout=TIMEOUT)
                if response.status_code in (403, 404):
                    response.raise_for_status()
                if 500 <= response.status_code < 600 and attempt == 0:
                    time.sleep(DELAY)
                    continue
                response.raise_for_status()
                if response.status_code != 200:
                    raise FetchError(f"Expected HTTP 200, got {response.status_code}")
                html = response.text
                cached_file.write_text(html, encoding="utf-8")
                self.live_fetches += 1
                time.sleep(DELAY)
                return html, "network"
            except (requests.Timeout, requests.ConnectionError) as exc:
                last_error = exc
                if attempt == 0:
                    time.sleep(DELAY)
                    continue
                break
            except requests.HTTPError as exc:
                last_error = exc
                status = exc.response.status_code if exc.response is not None else None
                if status is not None and status >= 500 and attempt == 0:
                    time.sleep(DELAY)
                    continue
                break
            except requests.RequestException as exc:
                last_error = exc
                break

        self.failed_fetches += 1
        raise FetchError(f"Could not fetch {url}: {last_error}") from last_error
