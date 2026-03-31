from __future__ import annotations

import hashlib
import logging
import re
import time
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlparse
from urllib.robotparser import RobotFileParser

import requests

from tl_pipeline.config import Settings
from tl_pipeline.storage.files import write_text

LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class CachedResponse:
    url: str
    status_code: int
    text: str
    cache_path: Path


class HttpClient:
    def __init__(self, settings: Settings, delay_override: float | None = None) -> None:
        self.settings = settings
        self.delay_seconds = delay_override if delay_override is not None else settings.request_delay_seconds
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": settings.user_agent})
        self._last_request_monotonic = 0.0
        self._robots: RobotFileParser | None = None

    def get_text(self, url: str, cache_dir: Path, force: bool = False) -> CachedResponse:
        cache_path = cache_dir / safe_cache_filename(url)
        if cache_path.exists() and not force:
            return CachedResponse(url=url, status_code=200, text=cache_path.read_text(encoding="utf-8"), cache_path=cache_path)
        self._assert_allowed(url)
        response = self._request_with_retry(url)
        response.raise_for_status()
        write_text(cache_path, response.text)
        return CachedResponse(url=url, status_code=response.status_code, text=response.text, cache_path=cache_path)

    def _request_with_retry(self, url: str) -> requests.Response:
        last_error: Exception | None = None
        for attempt in range(1, self.settings.max_retries + 1):
            try:
                self._sleep_if_needed()
                LOGGER.info("GET %s", url)
                response = self.session.get(url, timeout=self.settings.request_timeout_seconds)
                self._last_request_monotonic = time.monotonic()
                if response.status_code >= 500 and attempt < self.settings.max_retries:
                    time.sleep(min(attempt * 2, 10))
                    continue
                return response
            except requests.RequestException as exc:
                last_error = exc
                if attempt == self.settings.max_retries:
                    raise
                time.sleep(min(attempt * 2, 10))
        assert last_error is not None
        raise last_error

    def _sleep_if_needed(self) -> None:
        elapsed = time.monotonic() - self._last_request_monotonic
        remaining = self.delay_seconds - elapsed
        if remaining > 0:
            time.sleep(remaining)

    def _assert_allowed(self, url: str) -> None:
        robots = self._load_robots()
        if robots and not robots.can_fetch(self.settings.user_agent, url):
            raise RuntimeError(f"robots.txt disallows fetching {url}")

    def _load_robots(self) -> RobotFileParser | None:
        if self._robots is not None:
            return self._robots
        parsed = urlparse(self.settings.base_url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        parser = RobotFileParser()
        try:
            parser.set_url(robots_url)
            parser.read()
            self._robots = parser
        except Exception:
            LOGGER.warning("unable to read robots.txt from %s", robots_url)
            self._robots = None
        return self._robots

    @staticmethod
    def _cache_name(url: str) -> str:
        return safe_cache_stem(url)


def safe_cache_filename(url: str) -> str:
    return f"{safe_cache_stem(url)}.html"


def safe_cache_stem(url: str) -> str:
    parsed = urlparse(url)
    parts = [_slugify(part) for part in parsed.path.split("/") if part]
    query_pairs = parse_qsl(parsed.query, keep_blank_values=True)

    title_value = ""
    for key, value in query_pairs:
        if key == "title" and value:
            title_value = value
            break

    if title_value:
        slug_parts = _slug_from_title_value(title_value)
    elif parts:
        slug_parts = [parts[-1]]
    else:
        slug_parts = ["index"]

    if parsed.path.endswith("/index.php") and not title_value:
        slug_parts.append("index")

    slug = "_".join(part for part in slug_parts if part)
    slug = _slugify(slug) or "page"
    slug = slug[:80].rstrip("._-") or "page"
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:12]
    return f"{slug}_{digest}"


def _slug_from_title_value(title: str) -> list[str]:
    decoded = unquote(title)
    if ":" in decoded:
        prefix, remainder = decoded.split(":", 1)
        parts = [_slugify(prefix), _slugify(remainder)]
        return [part for part in parts if part]
    return [_slugify(decoded)]


def _slugify(value: str) -> str:
    cleaned = unquote(value).strip().lower()
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", cleaned)
    cleaned = re.sub(r"_+", "_", cleaned)
    return cleaned.strip("._-")
