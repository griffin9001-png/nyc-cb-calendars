"""Shared helpers: paths, polite HTTP, time, board codes, text normalization."""
import json, os, re, time, unicodedata, urllib.robotparser
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

import httpx, yaml

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
CONFIG = os.path.join(ROOT, "config")
STATE = os.path.join(ROOT, "state")
DATA = os.path.join(REPO, "data")
NY = ZoneInfo("America/New_York")
UA = "NYCivicHotItems/1.0 (+https://nyc-cb-calendars.onrender.com/about-bot; github.com/griffin9001-png/nyc-cb-calendars)"
BORO = {1: "MN", 2: "BX", 3: "BK", 4: "QN", 5: "SI"}
BORO_NAME = {1: "Manhattan", 2: "Bronx", 3: "Brooklyn", 4: "Queens", 5: "Staten Island"}


def code(cb):
    """BoroCD int (301) -> short code (BK1)."""
    return f"{BORO[cb // 100]}{cb % 100}"


def cb_of(c):
    """Short code (BK1) -> BoroCD int (301)."""
    inv = {v: k for k, v in BORO.items()}
    return inv[c[:2]] * 100 + int(c[2:])


def cfg(name):
    with open(os.path.join(CONFIG, name)) as f:
        return yaml.safe_load(f)


def now():
    return datetime.now(timezone.utc)


def iso(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def today_ny(at=None):
    return (at or now()).astimezone(NY).date()


def norm(t):
    """Lowercase, strip accents and punctuation, collapse spaces."""
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode()
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"[^a-z0-9&/ ]+", " ", t.lower()).replace("/", " / ")
    return " " + re.sub(r"\s+", " ", t).strip() + " "


def has(text_n, term_n):
    """Whole-word containment on normalized text."""
    return (" " + term_n.strip() + " ") in text_n


def read_json(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def write_json(path, obj, indent=1):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=indent, ensure_ascii=False, sort_keys=False)
        f.write("\n")
    os.replace(tmp, path)


class Fetcher:
    """HTTP client that honors robots.txt, identifies itself, spaces requests per host,
    and keeps ETag/Last-Modified so unchanged feeds cost one 304."""

    def __init__(self, delay=1.5, timeout=20):
        self.c = httpx.Client(headers={"User-Agent": UA}, timeout=timeout, follow_redirects=True)
        self.delay, self.last, self.robots = delay, {}, {}
        self.cache_path = os.path.join(STATE, "http_cache.json")
        self.cache = read_json(self.cache_path, {})

    def allowed(self, url):
        p = urlsplit(url)
        host = f"{p.scheme}://{p.netloc}"
        if host not in self.robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                r = self._get(host + "/robots.txt")
                if r.status_code >= 400 and r.status_code != 429:
                    rp.parse([])  # no robots.txt: everything allowed
                elif r.status_code == 429:
                    rp.parse(["User-agent: *", "Disallow: /"])
                else:
                    rp.parse(r.text.splitlines())
            except httpx.HTTPError:
                rp.parse([])
            self.robots[host] = rp
        return self.robots[host].can_fetch(UA, url)

    def _get(self, url, **kw):
        host = urlsplit(url).netloc
        wait = self.last.get(host, 0) + self.delay - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            return self.c.get(url, **kw)
        finally:
            self.last[host] = time.time()

    def get(self, url, conditional=False, check_robots=True, **kw):
        """Returns (status, response or None, note). status 'robots' when disallowed."""
        if check_robots and not self.allowed(url):
            return "robots", None, "disallowed by robots.txt"
        headers = dict(kw.pop("headers", {}))
        c = self.cache.get(url) if conditional else None
        if c:
            if c.get("etag"):
                headers["If-None-Match"] = c["etag"]
            if c.get("lm"):
                headers["If-Modified-Since"] = c["lm"]
        try:
            r = self._get(url, headers=headers, **kw)
        except httpx.HTTPError as e:
            return "error", None, f"{type(e).__name__}: {e}"[:200]
        if conditional and r.status_code == 200:
            self.cache[url] = {"etag": r.headers.get("etag"), "lm": r.headers.get("last-modified")}
        if r.status_code == 304:
            return "unchanged", r, ""
        if r.status_code >= 400:
            return "error", r, f"HTTP {r.status_code}"
        tollbit = "tollbit" in str(r.url)
        if tollbit:
            return "error", r, f"redirected to paid gateway {urlsplit(str(r.url)).netloc}"
        return "ok", r, ""

    def save(self):
        write_json(self.cache_path, self.cache, indent=0)
