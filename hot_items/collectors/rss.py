"""News RSS collector over config/sources.yaml."""
import calendar, re
from datetime import datetime, timezone

import feedparser

from ..common import cfg, iso
from .base import health, sig

SPONSORED = re.compile(r"\b(sponsored|paid post|advertorial|partner content)\b", re.I)


def _when(e):
    for k in ("published_parsed", "updated_parsed", "created_parsed"):
        t = e.get(k)
        if t:
            return iso(datetime.fromtimestamp(calendar.timegm(t), timezone.utc))
    return None


def collect(fetcher, feeds=None, check=False):
    feeds = feeds or [f for f in cfg("sources.yaml")["feeds"]]
    out, hl = [], []
    for f in feeds:
        name = f["name"]
        if not f.get("enabled"):
            hl.append(health("rss:" + name, "skipped", f.get("why", "disabled"), url=f.get("url")))
            continue
        status, r, note = fetcher.get(f["url"], conditional=not check)
        if status == "unchanged":
            hl.append(health("rss:" + name, "ok", "304 not modified", url=f["url"]))
            continue
        if status != "ok":
            hl.append(health("rss:" + name, status, note, url=f["url"]))
            continue
        d = feedparser.parse(r.content)
        if d.bozo and not d.entries:
            hl.append(health("rss:" + name, "error", f"not a feed: {str(d.bozo_exception)[:120]}", url=f["url"]))
            continue
        n = 0
        for e in d.entries:
            cats = " ".join(t.get("term", "") for t in e.get("tags", []) or [])
            if SPONSORED.search(cats + " " + e.get("title", "")):
                continue
            body = " ".join(c.get("value", "") for c in e.get("content", []) or []) or e.get("summary", "")
            links = re.findall(r'href="(https?://[^"]+)"', body)
            text = re.sub(r"<[^>]+>", " ", body)
            out.append(sig("news", e.get("link"), e.get("title"), text, _when(e), name,
                           districts=f["districts"], scope=f["scope"], links=links))
            n += 1
        newest = max((x["published"] or "" for x in out[-n:]), default="") if n else ""
        hl.append(health("rss:" + name, "ok" if n else "empty", f"newest item {newest[:10]}" if n else "no entries",
                         items=n, url=f["url"]))
    return out, hl


def searchable(f):
    """WordPress feeds answer <feed>?s=<query> with matching posts, including older ones."""
    u = f.get("url") or ""
    return f.get("enabled") and f.get("search", u.rstrip("/").endswith("/feed"))


def search(fetcher, items, feeds=None, max_requests=60):
    """Searches WordPress feeds for each item's place stems; used by the backtest and for high-baseline items."""
    feeds = [f for f in (feeds or cfg("sources.yaml")["feeds"]) if searchable(f)]
    out, n, errs = [], 0, 0
    for it in items:
        n = 0  # budget per item, so one item cannot use up the searches for the rest
        boro = it["board"][:2]
        fs = [f for f in feeds if f["districts"] == "all" or any(d.startswith(boro) for d in f["districts"])]
        for canon, variants in list(it["terms"]["places"].items())[:2]:
            q = min(variants, key=len)
            for f in fs:
                if n >= max_requests:
                    break
                n += 1
                url = f["url"].rstrip("/") + ("/" if f["url"].endswith("/") else "") + "?s=" + q.replace(" ", "+")
                st, r, note = fetcher.get(url)
                if st != "ok":
                    errs += 1
                    continue
                d = feedparser.parse(r.content)
                for e in d.entries:
                    body = " ".join(c.get("value", "") for c in e.get("content", []) or []) or e.get("summary", "")
                    out.append(sig("news", e.get("link"), e.get("title"), re.sub(r"<[^>]+>", " ", body), _when(e), f["name"],
                                   districts=f["districts"], scope=f["scope"], links=re.findall(r'href="(https?://[^"]+)"', body)))
    return out, [health("rss_search", "ok" if out else ("error" if errs else "empty"), f"{n} searches; {errs} failed", items=len(out))]
