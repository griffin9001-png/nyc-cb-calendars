"""Signal record and health helpers shared by collectors."""
import hashlib, re

from ..common import iso, now

URL_RE = re.compile(r"https?://[^\s\"'<>)\]]+")
PETITION_RE = re.compile(r"(?:https?://)?(?:www\.)?(?:change\.org/p/[\w-]+|c\.org/\w{6,}|actionnetwork\.org/(?:petitions|letters)/[\w-]+)", re.I)


def _abs(u):
    return u if u.startswith("http") else "https://" + u


def sig(source_type, url, title, text, published, outlet, author=None, districts=None, scope="local",
        engagement=None, links=None, extra=None):
    links = sorted(set((links or []) + URL_RE.findall(text or "")))
    s = {
        "id": hashlib.sha1((url or title or "").encode()).hexdigest()[:16],
        "type": source_type, "url": url, "title": (title or "").strip()[:300], "text": (text or "").strip()[:4000],
        "published": published, "outlet": outlet, "author": author or outlet,
        "districts": districts if districts is not None else [], "scope": scope,
        "engagement": engagement or {}, "links": links[:40],
        "petitions": sorted({_abs(m.group(0).split("?")[0].rstrip("/")) for m in PETITION_RE.finditer(" ".join(links) + " " + (text or ""))}),
        "collected_at": iso(now()),
    }
    if extra:
        s.update(extra)
    return s


def health(source, status, note="", items=0, url=None):
    return {"source": source, "status": status, "note": note, "items": items, "url": url, "checked_at": iso(now())}
