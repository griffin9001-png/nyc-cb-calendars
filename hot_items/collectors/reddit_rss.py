"""Reddit RSS: newest posts per subreddit, matched locally. Honors robots.txt; as of Dec 2026 reddit.com
disallows all paths for generic crawlers, so this logs 'robots' and collects nothing until that changes."""
import calendar
from datetime import datetime, timezone

import feedparser

from ..common import cfg, iso
from .base import health, sig


def collect(fetcher, check=False):
    subs = cfg("reddit.yaml")["subreddits"]
    out, hl = [], []
    for sub, dists in (list(subs.items())[:1] if check else subs.items()):
        url = f"https://www.reddit.com/r/{sub}/new/.rss"
        st, r, note = fetcher.get(url, conditional=True)
        if st == "robots":
            hl.append(health("reddit", "robots", "reddit.com robots.txt disallows all paths; collector skipped", url=url))
            break
        if st != "ok":
            hl.append(health(f"reddit:r/{sub}", st, note, url=url))
            continue
        d = feedparser.parse(r.content)
        for e in d.entries:
            t = e.get("updated_parsed") or e.get("published_parsed")
            out.append(sig("reddit", e.get("link"), e.get("title"), e.get("summary", ""),
                           iso(datetime.fromtimestamp(calendar.timegm(t), timezone.utc)) if t else None,
                           f"r/{sub}", author="reddit:" + (e.get("author") or "?"), districts=dists or [],
                           scope="local" if dists else "social"))
        hl.append(health(f"reddit:r/{sub}", "ok", items=len(d.entries), url=url))
    return out, hl
