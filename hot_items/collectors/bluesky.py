"""Bluesky post search. Queries are built per agenda item from its place names and project nouns."""
import os

from ..common import iso, now
from .base import health, sig

HOSTS = ["https://api.bsky.app", "https://public.api.bsky.app"]


def queries(terms, n=4):
    """2 to 4 queries per item: quoted park/landmark names, and place stem + project noun."""
    q = []
    nouns = [x for x in terms["nouns"] if len(x.split()) <= 2]
    for i, (canon, variants) in enumerate(list(terms["places"].items())[:3]):
        stem = min(variants, key=len)
        if " " in canon and not canon.split()[-1] in ("ave", "st", "blvd", "rd", "pl", "pkwy"):
            q.append(f'"{canon}"')
        for noun in nouns[: (2 if i == 0 else 1)]:
            q.append(f"{stem} {noun}")
        if not nouns:
            q.append(f'"{canon}"')
    out = []
    for x in q:
        if x not in out:
            out.append(x)
    return out[:n]


class Bluesky:
    def __init__(self, fetcher):
        self.f, self.host, self.token, self.note = fetcher, HOSTS[0], None, ""

    def _login(self):
        h, p = os.environ.get("BSKY_HANDLE"), os.environ.get("BSKY_APP_PASSWORD")
        if not (h and p):
            return False
        r = self.f.c.post("https://bsky.social/xrpc/com.atproto.server.createSession", json={"identifier": h, "password": p})
        if r.status_code != 200:
            self.note = f"login failed HTTP {r.status_code}"
            return False
        self.token, self.host = r.json()["accessJwt"], "https://bsky.social"
        return True

    def search(self, q, since=None, until=None, limit=100):
        params = {"q": q, "sort": "latest", "limit": limit}
        if since:
            params["since"] = since
        if until:
            params["until"] = until
        for attempt in range(3):
            headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
            st, r, note = self.f.get(self.host + "/xrpc/app.bsky.feed.searchPosts", check_robots=False,
                                     params=params, headers=headers)
            if st == "ok":
                return r.json().get("posts", []), ""
            code = r.status_code if r is not None else 0
            if code in (401, 403) and not self.token:
                nxt = HOSTS[HOSTS.index(self.host) + 1] if self.host in HOSTS[:-1] else None
                if nxt:
                    self.host = nxt
                    continue
                if self._login():
                    continue
            return [], note or f"HTTP {code}"
        return [], "gave up"


def to_signal(p, query, item_id=None):
    rec, a = p.get("record", {}), p.get("author", {})
    rkey = p["uri"].rsplit("/", 1)[-1]
    links = []
    for fc in rec.get("facets", []) or []:
        for ft in fc.get("features", []):
            if ft.get("uri"):
                links.append(ft["uri"])
    ext = (rec.get("embed") or {}).get("external") or {}
    if ext.get("uri"):
        links.append(ext["uri"])
    text = rec.get("text", "") + (" " + ext.get("title", "") + " " + ext.get("description", "") if ext else "")
    return sig("bluesky", f"https://bsky.app/profile/{a.get('handle')}/post/{rkey}", None, text,
               rec.get("createdAt") or p.get("indexedAt"), "Bluesky", author="bsky:" + a.get("handle", "?"),
               scope="social", links=links,
               engagement={"likes": p.get("likeCount", 0), "reposts": p.get("repostCount", 0) + p.get("quoteCount", 0),
                           "replies": p.get("replyCount", 0)},
               extra={"query": query, "query_item": item_id})


def collect(fetcher, items, since=None, until=None, check=False):
    bs, out, errs, n_q = Bluesky(fetcher), [], [], 0
    if check:
        posts, err = bs.search('"community board"', limit=5)
        return [], [health("bluesky", "ok" if posts else "error", err or f"host {bs.host}", items=len(posts))]
    for it in items:
        for q in queries(it["terms"]):
            n_q += 1
            posts, err = bs.search(q, since=since, until=until)
            if err:
                errs.append(f"{q}: {err}")
            out += [to_signal(p, q, it["item_id"]) for p in posts]
    st = "error" if errs and not out else ("ok" if out or n_q else "empty")
    return out, [health("bluesky", st, f"{n_q} queries on {bs.host}; {len(errs)} failed" + (f"; first: {errs[0]}" if errs else ""), items=len(out))]
