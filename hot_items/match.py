"""Attach signals to agenda items. Runs from the agenda outward: a signal attaches only when it names one of an
item's place names AND has geographic evidence for the item's district (or, for citywide outlets and social posts,
a project noun). Each signal attaches to at most one item."""
import re
from datetime import date, timedelta

from .common import cfg, norm, has, parse_iso, today_ny
from .terms import place_terms, term_set

BOARD_WORD = {"MN": ["manhattan", "mn"], "BX": ["bronx", "bx"], "BK": ["brooklyn", "bk"], "QN": ["queens", "qn"], "SI": ["staten island", "si"]}


def board_patterns(c):
    n, words = int(c[2:]), BOARD_WORD[c[:2]]
    pats = [rf"\b{w}\s*(?:community board|cb)\s*#?\s*0?{n}\b" for w in words]
    pats += [rf"\b(?:community board|cb)\s*#?\s*0?{n}\b[^.]{{0,40}}\b{words[0]}\b", rf"\b{words[0]}\s+cb\s*0?{n}\b",
             rf"\bcb\s*0?{n}\s*{words[1]}\b", rf"\b{words[1]}\s*0?{n}\b"]
    return re.compile("|".join(pats), re.I)


NYC = re.compile(r"\b(nyc|new york|brooklyn|queens|bronx|manhattan|staten island|harlem|community board|nycha|mta|nyc ?dot|nyc parks|council ?member|cm|mamdani)\b|@nyc|\b(?:bx|b|m|q|s)\d{1,3}\b(?=[^.]{0,40}\bbus)|\bbus\b[^.]{0,40}\b(?:bx|b|m|q|s)\d{1,3}\b", re.I)


def prepare(items, aliases=None, types=None):
    """Adds terms, normalized variants, neighborhoods and a board-mention regex to each item.
    Place terms that are only a piece of the district's own neighborhood names are dropped (not specific)."""
    aliases = aliases if aliases is not None else (cfg("aliases.yaml") or {})
    types = types or cfg("item_types.yaml")
    D = cfg("districts.yaml")
    for it in items:
        if "terms" not in it:
            it["terms"] = term_set(it, aliases, types)
        hoods = [norm(h).strip() for h in D[it["board"]]["neighborhoods"]]
        it["terms"]["places"] = {k: vs for k, vs in it["terms"]["places"].items()
                                 if not all(any(v in h for h in hoods) for v in vs)}
        it["_places"] = {k: [" " + v + " " for v in vs] for k, vs in it["terms"]["places"].items()}
        it["_nouns"] = [" " + n + sfx + " " for n in it["terms"]["nouns"] for sfx in ("", "s", "es")]
        it["_hoods"] = [" " + h + " " for h in hoods]
        it["_board_re"] = board_patterns(it["board"])
    return items


def matchable(it):
    return bool(it["terms"]["places"]) and not it.get("generic")


def _evidence(s, it, tn, matched, nplaces=1):
    """Returns (ok, strength). matched = the place variants found in the signal.
    strong = a full place name (multiword) was found, not just a one-word street stem."""
    strong = any(" " in v.strip() for v in matched)
    hood = any(h in tn and not any(h.strip() in v for v in matched) for h in it["_hoods"])
    board = bool(it["_board_re"].search(s["title"] + " " + s["text"]))
    noun = any(n in tn for n in it["_nouns"])
    ds = s["districts"] if isinstance(s["districts"], list) else []
    mine = it["board"] in ds
    cooc = nplaces >= 2  # two of the item's own places named together (DeKalb ... Lafayette)
    nyc = bool(NYC.search(s["title"] + " " + s["text"]))
    specific = strong or hood or board or cooc
    topical = noun or board  # the signal is about this kind of item, not just the place
    if s["type"] == "mobilize":
        ok = mine or hood or board
    elif s["scope"] == "citywide" or s["districts"] == "all":
        ok = topical and specific
    elif s["scope"] in ("local", "borough"):
        ok = mine and topical and specific
    else:  # social: Bluesky, Reddit, petitions
        ok = topical and (hood or board or mine or nyc or cooc) and (specific or nyc)
    return ok, 2 * board + hood + noun + mine + strong + cooc


def match(signals, items, at=None, history_days=30):
    """Sets s['item'] (item_id or None) and s['match'] details on each signal. Returns {item_id: [signals]}."""
    at_day = today_ny(at)
    cand = [it for it in items if matchable(it)]
    by_item = {}
    for s in signals:
        s["item"] = None
        s.pop("match", None)
        pub = s.get("published")
        if not pub:
            continue
        pday = parse_iso(pub).date()
        tn = norm(s["title"] + " " + s["text"])
        best = None
        for it in cand:
            md = date.fromisoformat(it["meeting_date"])
            if not (md - timedelta(days=history_days) <= pday <= md):
                continue
            matched = [v for vs in it["_places"].values() for v in vs if v in tn]
            if not matched:
                continue
            hits = [k for k, vs in it["_places"].items() if any(v in tn for v in vs)]
            ok, strength = _evidence(s, it, tn, matched, len(hits))
            if not ok:
                continue
            soon = (md - at_day).days if md >= at_day else 999 + (at_day - md).days
            key = (len(hits), strength + (1 if s.get("query_item") == it["item_id"] else 0), -soon)
            if best is None or key > best[0]:
                best = (key, it, hits)
        # Mobilize events that name the board but no place: attach to that board's next substantive item
        if best is None and s["type"] == "mobilize":
            for it in cand:
                md = date.fromisoformat(it["meeting_date"])
                if md >= pday and it["_board_re"].search(s["title"] + " " + s["text"]):
                    key = ((0, 0, -(md - at_day).days))
                    if best is None or key > best[0]:
                        best = (key, it, ["board mention"])
        if best:
            s["item"] = best[1]["item_id"]
            s["match"] = {"places": best[2], "strength": best[0][1]}
            by_item.setdefault(s["item"], []).append(s)
    return by_item


def unmatched_places(signals, items, min_signals=5, min_authors=2):
    """Place names in 5+ recent unmatched signals that match no upcoming item: the watchlist."""
    known = {v.strip() for it in items for vs in it["terms"]["places"].values() for v in vs}
    D = cfg("districts.yaml")
    hood_to_d = {}
    for c, d in D.items():
        for h in d["neighborhoods"]:
            hood_to_d.setdefault(" " + norm(h).strip() + " ", set()).add(c)
    agg = {}
    for s in signals:
        if s.get("item"):
            continue
        tn = norm(s["title"] + " " + s["text"])
        for canon, vs in place_terms(s["title"] + ". " + s["text"][:1500], aliases={}).items():
            if canon.endswith("?") or vs & known or any(v.strip() in h for v in vs for h in hood_to_d):
                continue
            a = agg.setdefault(canon, {"signals": {}, "authors": set(), "districts": {}})
            a["signals"][s["id"]] = s
            a["authors"].add(s["author"])
            ds = s["districts"] if isinstance(s["districts"], list) and len(s["districts"]) <= 3 else []
            for h, cs in hood_to_d.items():
                if h in tn:
                    ds = ds + sorted(cs)
            for d in ds:
                a["districts"][d] = a["districts"].get(d, 0) + 1
    out = []
    for canon, a in agg.items():
        if len(a["signals"]) >= min_signals and len(a["authors"]) >= min_authors and a["districts"]:
            ss = sorted(a["signals"].values(), key=lambda x: x["published"] or "")
            guess = max(a["districts"], key=a["districts"].get) if a["districts"] else None
            out.append({"term": canon, "district_guess": guess, "signal_count_7d": len(ss),
                        "first_seen": ss[0]["published"], "sample_links": [x["url"] for x in ss[-3:]]})
    return sorted(out, key=lambda x: -x["signal_count_7d"])
