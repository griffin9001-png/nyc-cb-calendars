"""Petition momentum: count signatures on petition URLs found in other signals.
Change.org petition pages (/p/<slug>) are allowed by its robots.txt; the sign pages are not and are never fetched."""
import json, os, re

from ..common import STATE, read_json, write_json, today_ny, iso, now
from .base import health, sig

PATH = os.path.join(STATE, "petitions.json")
COUNT_PATTERNS = [
    re.compile(r'"signatureCount"\s*:\s*\{[^}]*?"displayed"\s*:\s*(\d+)'),
    re.compile(r'"signatureCount"\s*:\s*(\d+)'),
    re.compile(r'"signature_count"\s*:\s*(\d+)'),
    re.compile(r'"total_signatures"\s*:\s*(\d+)'),
    re.compile(r'([\d,]{1,9})\s+(?:have signed|signatures|people have signed)', re.I),
]
LOCAL_BADGE = re.compile(r"(verified|local) constituent|constituents? (?:have|has) signed", re.I)


def parse(html):
    out = {"count": None, "title": None, "local_badge": bool(LOCAL_BADGE.search(html))}
    for p in COUNT_PATTERNS:
        m = p.search(html)
        if m:
            out["count"] = int(m.group(1).replace(",", ""))
            break
    m = re.search(r'<meta property="og:title" content="([^"]+)"', html) or re.search(r"<title>([^<]+)</title>", html)
    if m:
        out["title"] = m.group(1).strip()
    m = re.search(r'<meta property="og:description" content="([^"]+)"', html)
    out["description"] = m.group(1).strip() if m else ""
    if (out["title"] or "").lower().startswith("sign the petition") and out["description"]:
        out["title"] = out["description"][:200]
    return out


def collect(fetcher, signals, check=False):
    store = read_json(PATH, {})
    aliases = store.pop("_aliases", {})  # short link -> canonical petition URL
    found = set()
    for u in {u for s in signals for u in s.get("petitions", [])}:
        if "c.org/" in u and "change.org" not in u:
            if u not in aliases:
                st, r, _ = fetcher.get(u, check_robots=False)  # c.org only redirects; resolve once
                if r is not None and "change.org/p/" in str(r.url):
                    aliases[u] = str(r.url).split("?")[0].rstrip("/")
            if u in aliases:
                found.add(aliases[u])
        else:
            found.add(u)
    urls = sorted(found | set(store))
    # date a petition by its first mention, not by when this job first saw it
    for s in signals:
        for u in s.get("petitions", []):
            cu = aliases.get(u, u)
            if s.get("published") and cu in found:
                rec = store.setdefault(cu, {"first_seen": s["published"], "counts": {}})
                rec["first_seen"] = min(rec["first_seen"], s["published"])
    day, errs, out, counted = today_ny().isoformat(), [], [], 0
    if check:
        urls = urls[:1]
        if not urls:
            ok = fetcher.allowed("https://www.change.org/p/example")
            return [], [health("petitions", "ok" if ok else "robots", "no petition URLs seen yet; change.org /p/ pages allowed by robots.txt" if ok else "robots.txt disallows /p/")]
    for u in urls:
        rec = store.setdefault(u, {"first_seen": iso(now()), "counts": {}})
        if day in rec["counts"]:
            continue
        st, r, note = fetcher.get(u)
        if st != "ok":
            errs.append(f"{u}: {note}")
            rec["last_error"] = note
            continue
        p = parse(r.text)
        rec.update({"title": p["title"] or rec.get("title"), "description": p["description"], "local_badge": p["local_badge"]})
        if p["count"] is not None:
            rec["counts"][day] = p["count"]
            counted += 1
        else:
            rec["last_error"] = "count not in raw HTML"
    for u, rec in store.items():
        if u.startswith("_"):
            continue
        out.append(sig("petition", u, rec.get("title"), rec.get("description", ""), rec["first_seen"],
                       "Change.org" if "change.org" in u else "Action Network", author="petition:" + u, scope="social",
                       extra={"counts": rec["counts"], "local_badge": rec.get("local_badge", False)}))
    write_json(PATH, dict(store, _aliases=aliases))
    st = "error" if errs and not counted and urls else ("ok" if urls else "empty")
    return out, [health("petitions", st, f"{len(urls)} petitions, {counted} counted today; {len(errs)} failed", items=len(urls))]
