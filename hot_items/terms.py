"""Term sets per agenda item: place names (with aliases) and project nouns."""
import re

from .common import cfg, norm

SUFFIX = {"avenue": "ave", "ave": "ave", "av": "ave", "street": "st", "st": "st", "boulevard": "blvd", "blvd": "blvd",
          "road": "rd", "rd": "rd", "parkway": "pkwy", "pkwy": "pkwy", "place": "pl", "pl": "pl", "plaza": "plaza",
          "park": "park", "playground": "playground", "square": "square", "sq": "square", "houses": "houses",
          "bridge": "bridge", "expressway": "expressway", "expwy": "expressway", "highway": "highway", "hwy": "highway",
          "lane": "lane", "drive": "drive", "dr": "drive", "terrace": "terrace", "court": "court", "turnpike": "turnpike",
          "greenway": "greenway", "pier": "pier", "beach": "beach", "field": "field", "fields": "fields",
          "garden": "garden", "gardens": "gardens", "library": "library", "station": "station", "terminal": "terminal",
          "yard": "yard", "yards": "yards", "houses": "houses", "pool": "pool", "rink": "rink", "center": "center"}
LONG = {"ave": ["avenue", "av"], "st": ["street"], "blvd": ["boulevard"], "rd": ["road"], "pkwy": ["parkway"],
        "pl": ["place"], "square": ["sq"], "expressway": ["expwy"], "highway": ["hwy"], "drive": ["dr"]}
STREETY = {"ave", "st", "blvd", "rd", "pkwy", "pl", "drive", "lane", "terrace", "court", "turnpike", "expressway", "highway"}
WORD = r"(?:[A-Z][\w'’.-]*|\d+(?:st|nd|rd|th)|of|the|de|la|van)"
PLACE = re.compile(rf"\b((?:{WORD}\s+){{0,3}}{WORD})\s+((?i:{'|'.join(sorted(SUFFIX, key=len, reverse=True))}))\b\.?")
INTERSECT = re.compile(r"\b([A-Z][a-zA-Z'’.-]{3,})\s*(?:/|&)\s*([A-Z][a-zA-Z'’.-]{3,})\b")
STOP_STEM = {"main", "park", "central", "union", "church", "grand", "west", "east", "north", "south", "new", "old",
             "bay", "ocean", "river", "first", "second", "third", "fourth", "fifth", "the", "and", "public", "community",
             "board", "city", "state", "liquor", "street", "avenue", "committee", "parks", "transportation", "land",
             "housing", "budget", "youth", "health", "school", "district", "cb", "dot", "dep", "nycha", "full",
             "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "president", "chair",
             "march", "april", "june", "july", "brooklyn", "queens", "bronx", "manhattan", "staten", "island", "new york"}
LEAD_STOP = {"the", "of", "on", "at", "in", "for", "to", "and", "a", "an", "re", "presentation", "proposed", "update",
             "review", "discussion", "vote", "application", "new", "nyc", "dot", "dpr", "nycha", "hpd", "dcp", "protected", "bike",
             "bus", "two-way", "parking", "street", "streets", "open", "public", "proposal", "plan", "safety", "pedestrian",
             "and", "with", "from", "between", "near", "parks", "department", "nypd", "mta", "sla", "dsny", "co-naming"}


_NOUN_WORDS = None
_STEMS = None
STREET_CTX = re.compile(r"\b(bike|bus|lane|lanes|street|avenue|ave|traffic|intersection|redesign|crosswalk|signal|plaza)\b", re.I)
COMMITTEE = {"safety", "consumer", "affairs", "recreation", "environment", "housing", "health", "education", "youth",
             "services", "transportation", "zoning", "economic", "development", "licensing", "permits", "aging",
             "seniors", "culture", "sanitation", "landmarks", "waterfront", "business", "human", "social", "quality",
             "life", "cultural", "arts", "libraries", "public", "parks", "land", "budget", "executive", "outreach"}


def _street_stems():
    global _STEMS
    if _STEMS is None:
        import os
        from .common import CONFIG
        with open(os.path.join(CONFIG, "street_stems.txt")) as f:
            _STEMS = {l.strip() for l in f if l.strip() and not l.startswith("#")}
    return _STEMS



def _clean_name(words):
    global _NOUN_WORDS
    if _NOUN_WORDS is None:
        t = cfg("item_types.yaml")
        _NOUN_WORDS = {w for lvl in t.values() for p in lvl for w in norm(p).split()} | {"proposed", "proposal"}
    ws = words.split()
    while ws and (ws[0].lower().strip(".'’") in LEAD_STOP or ws[0].lower().strip(".'’") in _NOUN_WORDS):
        ws = ws[1:]
    return " ".join(ws)


def place_terms(text, aliases=None):
    """Returns {canonical: set(variants)} of normalized place terms found in text."""
    aliases = aliases if aliases is not None else (cfg("aliases.yaml") or {})
    found = {}
    for m in PLACE.finditer(text or ""):
        name, suf = _clean_name(m.group(1)), SUFFIX[m.group(2).lower()]
        if not name or name.lower() in STOP_STEM:
            continue
        canon = norm(f"{name} {suf}").strip()
        v = {canon}
        for alt in LONG.get(suf, []):
            v.add(norm(f"{name} {alt}").strip())
        stem = norm(name).strip()
        if suf in STREETY and len(stem) >= 5 and stem not in STOP_STEM and not stem.isdigit():
            v.add(stem)
        found.setdefault(canon, set()).update(v)
    # "DeKalb/Lafayette" style intersections: each side becomes a street stem when it is a known street,
    # or when the item is about streets and the word is not a committee/topic word
    streety = bool(STREET_CTX.search(text or ""))
    for m in INTERSECT.finditer(text or ""):
        for side in m.groups():
            st = norm(side).strip()
            if len(st) < 5 or st in STOP_STEM or st in SUFFIX or st in COMMITTEE or any(st in v for v in found.values()):
                continue
            if st in _street_stems() or streety:
                found[st] = {st}
    # aliases: an alias group joins the entry it overlaps, or becomes its own entry when named in the text
    tn = norm(text)
    for k, vs in aliases.items():
        g = {norm(k).strip(), *[norm(x).strip() for x in (vs or [])]}
        hit = [key for key, v in found.items() if v & g]
        if hit:
            for key in hit:
                found[key] |= g
        elif any((" " + x + " ") in tn for x in g if len(x) >= 5):
            found[norm(k).strip()] = set(g)
    return found


def project_nouns(text, types=None):
    """(level, [nouns found]) from item_types.yaml."""
    types = types or cfg("item_types.yaml")
    tn, hits, level = norm(text), [], None
    for lvl in ("high", "medium", "low"):
        for p in types.get(lvl, []):
            if (" " + norm(p).strip() + " ") in tn:
                if lvl != "low":
                    hits.append(norm(p).strip())
                level = level or lvl
    return level or "low", hits


def all_project_nouns(types=None):
    types = types or cfg("item_types.yaml")
    return sorted({norm(p).strip() for lvl in ("high", "medium") for p in types.get(lvl, [])})


def term_set(item, aliases=None, types=None):
    text = item["title"]
    places = place_terms(text, aliases)
    level, nouns = project_nouns(text + " " + " ".join(item.get("kw", [])), types)
    return {"places": {k: sorted(v) for k, v in places.items()}, "nouns": nouns, "level": level}
