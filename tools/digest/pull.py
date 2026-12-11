"""Draft pull for the monthly "tea" digest: news from the hot-items feeds over the past N days,
tagged with site topics (data.js INTERESTS) and community districts.

python -m tools.digest.pull [--days 31]   -> data/digest_raw.json
District evidence, strongest first: a "Community Board N" mention, a geocoded street address,
a neighborhood name from hot_items/config/districts.yaml, a local outlet that covers one district."""
import argparse, calendar, json, os, re, sys
from datetime import datetime, timedelta, timezone

import feedparser, httpx

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from hot_items.common import cfg, norm, has, Fetcher, code, BORO_NAME
from hot_items.collectors.rss import SPONSORED, searchable
from hot_items.match import board_patterns
from hot_items.geo import district_at

GEOCACHE = os.path.join(os.path.dirname(__file__), "geocache.json")
OUT = os.path.join(ROOT, "data", "digest_raw.json")
STREET = r"(?:Street|St|Avenue|Ave|Boulevard|Blvd|Road|Rd|Place|Pl|Parkway|Pkwy|Drive|Dr|Lane|Ln|Terrace|Court|Ct|Highway|Hwy|Broadway|Concourse|Expressway)"
ADDR = re.compile(r"\b(\d{1,5}(?:-\d{1,4})?)\s+((?:[NSEW]\.?\s)?(?:[A-Z0-9][\w'’-]*\s){0,3}?" + STREET + r")\b")
BOROS = {"manhattan": 1, "new york": 1, "bronx": 2, "brooklyn": 3, "queens": 4, "staten island": 5}
# civic filter: skip crime blotter, sports and culture listings unless a topic keyword shows up in the title or lede
SKIP = re.compile(r"\b(nets|knicks|yankees|mets|rangers|giants|jets|liberty|recipe|horoscope|review:|obituar)", re.I)


def interests():
    s = open(os.path.join(ROOT, "data.js")).read()
    I = json.loads(re.search(r"const INTERESTS=(.*);\n", s).group(1))
    out = {}
    for i in I:
        words = sorted({*i["k"], *i["c"]} - ({"park"} if i["id"] == "rec" else set()), key=len, reverse=True)
        out[i["id"]] = (i["l"], re.compile(r"\b(" + "|".join(re.escape(w) for w in words) + r")(s|es|e|al)?\b", re.I))
    return out


def when(e):
    for k in ("published_parsed", "updated_parsed"):
        t = e.get(k)
        if t:
            return datetime.fromtimestamp(calendar.timegm(t), timezone.utc)
    return None


def pull_feed(fx, f, cutoff, max_pages=12):
    items, page = [], 1
    while page <= max_pages:
        url = f["url"] if page == 1 else f["url"] + ("&" if "?" in f["url"] else "?") + f"paged={page}"
        st, r, note = fx.get(url)
        if st != "ok":
            break
        d = feedparser.parse(r.content)
        if not d.entries:
            break
        oldest = None
        for e in d.entries:
            t = when(e)
            oldest = t if oldest is None or (t and t < oldest) else oldest
            if not t or t < cutoff:
                continue
            cats = " ".join(x.get("term", "") for x in e.get("tags", []) or [])
            if SPONSORED.search(cats + " " + e.get("title", "")):
                continue
            body = " ".join(c.get("value", "") for c in e.get("content", []) or []) or e.get("summary", "")
            text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip()
            items.append({"url": e.get("link"), "title": re.sub(r"\s+", " ", e.get("title", "")).strip(), "text": text[:6000],
                          "published": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "outlet": f["name"], "feed_districts": f["districts"],
                          "scope": f["scope"], "cats": cats})
        if not searchable(f) or (oldest and oldest < cutoff):
            break
        page += 1
    return items


def geocode(q, cache, client):
    if q in cache:
        return cache[q]
    try:
        r = client.get("https://geosearch.planninglabs.nyc/v2/search", params={"text": q, "size": 1})
        fs = r.json().get("features", [])
        pr = fs[0]["properties"] if fs else {}
        if fs and pr.get("confidence", 0) >= 0.8 and pr.get("accuracy") == "point" and re.match(r"\d", pr.get("label", "")):
            lon, lat = fs[0]["geometry"]["coordinates"]
            cache[q] = district_at(lat, lon)
        else:
            cache[q] = None
    except Exception:
        return None
    return cache[q]


OUTLET_NB = re.compile(r"\b(bushwick daily|greenpointers|upper east site|harlem world(?: magazine)?|harlem community news|west side rag|tribeca citizen|ev grieve|canarsie courier|brooklyn home reporter|manhattan times|bronx times|bronx free press|queens ledger|queens gazette|the wave|rockaway times|w42st|brownstoner|bkreader|the greenline|red hook star-revue|town & village)\b", re.I)
BOILER = re.compile(r"(The post .{0,200}? appeared first on .{0,80}?\.|Sign up for .{0,200}?newsletter.{0,80}?\.|Read more:.*$)", re.I)


def clean(it):
    return OUTLET_NB.sub(" ", BOILER.sub(" ", it["title"] + ". " + it["text"][:2500]))


def districts_of(it, dcfg, pats, cache, client):
    txt = clean(it)
    n = norm(txt)
    ev = {}
    for c, p in pats.items():
        if p.search(txt):
            ev[c] = "board"
    # addresses with a borough named in the same story
    boro = [b for w, b in BOROS.items() if has(n, w)]
    if len(set(boro)) == 1:
        bname = BORO_NAME[boro[0]]
        for m in list(ADDR.finditer(txt))[:4]:
            c = geocode(f"{m.group(1)} {m.group(2)}, {bname}", cache, client)
            if c and c[:2] == code(boro[0] * 100 + 1)[:2]:
                ev.setdefault(c, "address")
    for c, d in dcfg.items():
        for nb in d.get("neighborhoods", []):
            if has(n, norm(nb)):
                ev.setdefault(c, "neighborhood")
                break
    fd = it["feed_districts"]
    if fd != "all" and isinstance(fd, list):
        if len(fd) == 1:
            ev.setdefault(fd[0], "local outlet")
        else:  # multi-district local outlet: keep only districts it covers when other evidence names several
            loc = {c: v for c, v in ev.items() if c in fd}
            if loc:
                ev = {**loc, **{c: v for c, v in ev.items() if v == "board"}}
    return ev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=31)
    ap.add_argument("--offline", action="store_true", help="re-tag the stories saved by the last pull")
    a = ap.parse_args()
    cutoff = datetime.now(timezone.utc) - timedelta(days=a.days)
    RAW = os.path.join(os.path.dirname(__file__), "raw_cache.json")  # not committed
    if a.offline:
        raw = json.load(open(RAW))
    else:
        fx = Fetcher(delay=1.0)
        feeds = [f for f in cfg("sources.yaml")["feeds"] if f.get("enabled") and f.get("kind", "rss") == "rss"]
        raw, seen = [], set()
        for f in feeds:
            got = pull_feed(fx, f, cutoff)
            print(f"{f['name']:<34} {len(got)}", file=sys.stderr)
            for it in got:
                if it["url"] and it["url"] not in seen:
                    seen.add(it["url"]); raw.append(it)
        json.dump(raw, open(RAW, "w"))
    I = interests()
    dcfg = cfg("districts.yaml")
    pats = {c: board_patterns(c) for c in dcfg}
    cache = json.load(open(GEOCACHE)) if os.path.exists(GEOCACHE) else {}
    client = httpx.Client(timeout=15)
    out = []
    for it in raw:
        head = OUTLET_NB.sub(" ", it["title"] + ". " + BOILER.sub(" ", it["text"][:600]))
        if SKIP.search(it["title"]):
            continue
        pos = {k: (0 if rx.search(it["title"]) else 1, m.start()) for k, (l, rx) in I.items() for m in [rx.search(head)] if m}
        tops = sorted(pos, key=pos.get)[:3]
        if not tops:
            continue
        ev = districts_of(it, dcfg, pats, cache, client)
        out.append({"id": abs(hash(it["url"])) % 10**10, "url": it["url"], "title": it["title"], "outlet": it["outlet"],
                    "published": it["published"], "topics": tops, "districts": ev, "scope": it["scope"],
                    "lede": BOILER.sub(" ", it["text"])[:700].strip()})
    json.dump(cache, open(GEOCACHE, "w"), indent=0, sort_keys=True)
    out.sort(key=lambda x: x["published"], reverse=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "days": a.days, "items": out},
              open(OUT, "w"), indent=1, ensure_ascii=False)
    loc = sum(1 for x in out if x["districts"])
    print(f"{len(raw)} stories, {len(out)} on a topic, {loc} tied to a district", file=sys.stderr)


if __name__ == "__main__":
    main()
