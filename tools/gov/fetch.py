"""Fetch upcoming NYC government public meetings and hearings (other than community boards).

Source: City Record Online on NYC Open Data (dataset dg92-zbpx), section
"Public Hearings and Meetings". Locations are geocoded with NYC Planning's GeoSearch.
Writes ../../gov.js with globals GOV_UPDATED and GOV.

Usage: python3 tools/gov/fetch.py [--days 60]
"""
import datetime, html, json, os, re, sys, urllib.parse, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "gov.js")
CACHE = os.path.join(os.path.dirname(__file__), "geocache.json")
CROL = "https://data.cityofnewyork.us/resource/dg92-zbpx.json"
GEO = "https://geosearch.planninglabs.nyc/v2/search"
NOTICE = "https://a856-cityrecord.nyc.gov/RequestDetail/{}"
UA = {"User-Agent": "CommuniTea civic meeting finder (github.com/griffin9001-png/nyc-cb-calendars)"}

# Agencies already covered by the community board layer.
SKIP_AGENCIES = {"Community Boards"}

# Agency -> (category code used by the app, short body label). Unknown agencies fall back to ("gov", agency name).
AGENCY = {
    "City Planning Commission": ("landuse", "City Planning Commission"),
    "City Planning": ("landuse", "City Planning"),
    "Landmarks Preservation Commission": ("landuse", "Landmarks Preservation Commission"),
    "Board of Standards and Appeals": ("landuse", "Board of Standards and Appeals"),
    "Public Design Commission": ("landuse", "Public Design Commission"),
    "Franchise and Concession Review Committee": ("econ", "Franchise and Concession Review Committee"),
    "Citywide Administrative Services": ("gov", "Citywide Administrative Services"),
    "Transportation": ("transport", "Dept. of Transportation"),
    "Metropolitan Transportation Authority": ("transport", "MTA"),
    "Taxi and Limousine Commission": ("transport", "Taxi and Limousine Commission"),
    "Parks and Recreation": ("parks", "Parks Department"),
    "Housing Authority": ("services", "NYCHA"),
    "Housing Preservation and Development": ("landuse", "Housing Preservation and Development"),
    "Rent Guidelines Board": ("services", "Rent Guidelines Board"),
    "Environmental Protection": ("env", "Environmental Protection"),
    "Water Board": ("env", "NYC Water Board"),
    "Sanitation": ("env", "Sanitation"),
    "Education": ("youth", "Dept. of Education"),
    "Panel for Educational Policy": ("youth", "Panel for Educational Policy"),
    "City University": ("youth", "CUNY"),
    "Youth and Community Development": ("youth", "Youth and Community Development"),
    "Health and Mental Hygiene": ("human", "Health Department"),
    "Board of Health": ("human", "Board of Health"),
    "Health and Hospitals Corporation": ("human", "NYC Health + Hospitals"),
    "Social Services": ("human", "Social Services"),
    "Aging": ("human", "Dept. for the Aging"),
    "Civilian Complaint Review Board": ("safety", "Civilian Complaint Review Board"),
    "Board of Correction": ("safety", "Board of Correction"),
    "Police": ("safety", "NYPD"),
    "Fire": ("safety", "FDNY"),
    "Consumer and Worker Protection": ("econ", "Consumer and Worker Protection"),
    "Small Business Services": ("econ", "Small Business Services"),
    "Economic Development Corporation": ("econ", "NYC EDC"),
    "Industrial Development Agency": ("econ", "Industrial Development Agency"),
    "Build NYC Resource Corporation": ("econ", "Build NYC"),
    "Borough President - Manhattan": ("gov", "Manhattan Borough President"),
    "Borough President - Brooklyn": ("gov", "Brooklyn Borough President"),
    "Borough President - Bronx": ("gov", "Bronx Borough President"),
    "Borough President - Queens": ("gov", "Queens Borough President"),
    "Borough President - Staten Island": ("gov", "Staten Island Borough President"),
    "City Council": ("gov", "City Council"),
    "Comptroller": ("gov", "Comptroller"),
    "Campaign Finance Board": ("gov", "Campaign Finance Board"),
    "Board of Elections": ("gov", "Board of Elections"),
    "Procurement Policy Board": ("gov", "Procurement Policy Board"),
}

MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE_RE = re.compile(rf"\b({MONTHS})\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(20\d\d)", re.I)
TIME_RE = re.compile(r"\b(\d{1,2})(?::(\d\d))?\s*([ap])\.?\s*m\b\.?", re.I)
ONLINE_RE = re.compile(r"\b(zoom|webex|teams|conference call|remotely|virtual(ly)?|livestream|video ?conference)\b", re.I)


def get_json(url, params=None):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def text_of(h):
    t = html.unescape(re.sub(r"<[^>]+>", " ", h or "")).replace("\u001a", "'")
    return " ".join(t.split())


def fmt_time(h, m, ap):
    return f"{int(h)}:{m or '00'} {ap.upper()}M"


def parse_when(row, body, today):
    """Return (YYYY-MM-DD, 'h:mm AM' or 'Time TBC') for the meeting, or None if it is past or unknown."""
    ev = row.get("event_date")
    if ev:
        d, t = ev[:10], ev[11:16]
        tt = "Time TBC" if t == "00:00" else datetime.datetime.strptime(t, "%H:%M").strftime("%-I:%M %p")
        if t == "00:00":
            m = TIME_RE.search(body)
            if m:
                tt = fmt_time(*m.groups())
        return (d, tt) if d >= today else None
    # No structured date: take the first future date written in the notice text.
    for m in DATE_RE.finditer(body):
        try:
            d = datetime.datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%B %d %Y").date().isoformat()
        except ValueError:
            continue
        if d >= today:
            tm = TIME_RE.search(body, m.end(), m.end() + 80)
            return d, fmt_time(*tm.groups()) if tm else "Time TBC"
    return None


def geocode(q, cache):
    if q in cache:
        return cache[q]
    ll = None
    try:
        fs = get_json(GEO, {"text": q, "size": 1}).get("features", [])
        if fs and fs[0]["properties"].get("confidence", 1) >= 0.6:
            lon, lat = fs[0]["geometry"]["coordinates"]
            if 40.47 < lat < 40.93 and -74.28 < lon < -73.68:  # inside NYC
                ll = [round(lat, 6), round(lon, 6)]
    except Exception as e:
        print("geocode failed:", q, e, file=sys.stderr)
    cache[q] = ll
    return ll


def summary(body, limit=260):
    s = re.sub(r"^NOTICE IS HEREBY GIVEN,?( PURSUANT TO LAW,?)?( THAT)?\s*", "", body, flags=re.I)
    return s if len(s) <= limit else s[:limit].rsplit(" ", 1)[0] + "…"


def main():
    days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 60
    today = datetime.date.today()
    lo, hi = today.isoformat(), (today + datetime.timedelta(days=days)).isoformat()
    since = (today - datetime.timedelta(days=90)).isoformat()
    rows = get_json(CROL, {
        "$where": f"section_name='Public Hearings and Meetings' AND (event_date>='{lo}' OR (event_date IS NULL AND start_date>='{since}'))",
        "$limit": 5000, "$order": "start_date DESC"})
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    out, seen = [], set()
    for r in rows:
        ag = r.get("agency_name", "").strip()
        if ag in SKIP_AGENCIES:
            continue
        body = text_of(r.get("additional_description_1", ""))
        w = parse_when(r, body, lo)
        if not w or w[0] > hi:
            continue
        key = (ag, r.get("short_title", ""), w[0])
        if key in seen:  # the same notice often runs on several days
            continue
        seen.add(key)
        cat, label = AGENCY.get(ag, ("gov", ag))
        street = (r.get("street_address_1") or "").strip()
        place = (r.get("building_name") or "").strip()
        city, zc = (r.get("city") or "New York").strip(), (r.get("zip_code") or "").strip()
        online = not street and bool(ONLINE_RE.search(body))
        ll = geocode(f"{street}, {city}, NY {zc}".strip(), cache) if street else None
        out.append({
            "id": r["request_id"], "ag": label, "cat": cat, "kind": r.get("type_of_notice_description", ""),
            "title": " ".join(r.get("short_title", "").split()), "d": w[0], "t": w[1],
            "place": place, "addr": ", ".join(x for x in [street, (r.get("street_address_2") or "").strip(), f"{city}, NY {zc}".strip()] if x) if street else "",
            "ll": ll, "online": online, "sum": summary(body), "src": NOTICE.format(r["request_id"]),
        })
    out.sort(key=lambda m: (m["d"], m["t"]))
    json.dump(cache, open(CACHE, "w"), indent=0, sort_keys=True)
    with open(OUT, "w") as f:
        f.write("/* Other NYC government public meetings and hearings, from City Record Online. Generated by tools/gov/fetch.py; do not edit. */\n")
        f.write(f"const GOV_UPDATED={json.dumps(today.isoformat())};\nconst GOV={json.dumps(out, ensure_ascii=False, separators=(',', ':'))};\n")
    print(f"wrote {len(out)} meetings ({sum(1 for m in out if m['ll'])} mapped, {sum(1 for m in out if m['online'])} online) to gov.js")


if __name__ == "__main__":
    main()
