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
SKIP_AGENCIES = {"Community Boards",
                 "Board Meetings"}  # standing "meets twice monthly" boilerplate with no specific date

# Agency -> (category code used by the app, short body label). Unknown agencies fall back to ("gov", agency name).
AGENCY = {
    "City Planning Commission": ("landuse", "City Planning Commission"),
    "City Planning": ("landuse", "City Planning"),
    "Landmarks Preservation Commission": ("landuse", "Landmarks Preservation Commission"),
    "Board of Standards and Appeals": ("landuse", "Board of Standards and Appeals"),
    "Public Design Commission": ("landuse", "Public Design Commission"),
    "Franchise and Concession Review Committee": ("econ", "Franchise and Concession Review Committee"),
    "Citywide Administrative Services": ("gov", "Citywide Administrative Services"),
    "Transportation": ("transport", "Transportation Department"),
    "Metropolitan Transportation Authority": ("transport", "Metropolitan Transportation Authority"),
    "Taxi and Limousine Commission": ("transport", "Taxi and Limousine Commission"),
    "Parks and Recreation": ("parks", "Parks Department"),
    "Housing Authority": ("services", "NYC Housing Authority"),
    "Housing Preservation and Development": ("landuse", "Housing Preservation and Development"),
    "Rent Guidelines Board": ("services", "Rent Guidelines Board"),
    "Environmental Protection": ("env", "Environmental Protection"),
    "Water Board": ("env", "NYC Water Board"),
    "Sanitation": ("env", "Sanitation"),
    "Education": ("youth", "Education Department"),
    "Panel for Educational Policy": ("youth", "Panel for Educational Policy"),
    "City University": ("youth", "City University of New York"),
    "Youth and Community Development": ("youth", "Youth and Community Development"),
    "Health and Mental Hygiene": ("human", "Health Department"),
    "Board of Health": ("human", "Board of Health"),
    "Health and Hospitals Corporation": ("human", "NYC Health + Hospitals"),
    "Social Services": ("human", "Social Services"),
    "Aging": ("human", "Dept. for the Aging"),
    "Civilian Complaint Review Board": ("safety", "Civilian Complaint Review Board"),
    "Board of Correction": ("safety", "Board of Correction"),
    "Police": ("safety", "Police Department"),
    "Fire": ("safety", "Fire Department"),
    "Consumer and Worker Protection": ("econ", "Consumer and Worker Protection"),
    "Small Business Services": ("econ", "Small Business Services"),
    "Economic Development Corporation": ("econ", "Economic Development Corporation"),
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
    return clean(html.unescape(re.sub(r"<[^>]+>", " ", h or "")))


def clean(s):
    """Collapse whitespace (including non-breaking spaces) and fix the SUB character City Record uses for apostrophes."""
    return " ".join((s or "").replace("\u001a", "'").split())


SMALL = {"a", "an", "and", "at", "by", "for", "in", "of", "on", "or", "the", "to", "via"}
KEEP_UP = {"NYC", "NYCHA", "CUNY", "MTA", "DOT", "PPB", "BSA", "LPC", "EEPC", "BERS", "TLC", "CCRB", "EDC", "DCAS", "HPD", "II", "III", "IV"}


def tidy_title(t):
    """Sentence-friendly case for titles printed in all capitals."""
    t = clean(t)
    if not t or t != t.upper():
        return t
    out = []
    for i, w in enumerate(t.split()):
        core = w.strip("(),.:;")
        if core in KEEP_UP:
            out.append(w)
        elif i and core.lower() in SMALL:
            out.append(w.lower())
        else:
            out.append(w.capitalize())
    return " ".join(out)


# "... in the Ceremonial Room on the 5th Floor of 90 Church Street, New York, New York 10007"
STREET = r"(?:Street|St\.?|Avenue|Ave\.?|Broadway|Place|Plaza|Boulevard|Blvd\.?|Road|Rd\.?|Drive|Lane|Parkway|Way|Square|Slip)"
ADDR_RE = re.compile(rf"\b(\d{{1,5}}(?:-\d{{1,4}})?\s+(?:(?:[NSEW]\.?|North|South|East|West)\s+)?(?:\d{{1,3}}(?:st|nd|rd|th)?\s+|[A-Z][A-Za-z']+\s+){{0,3}}{STREET})"
                     rf"(?:,?\s+(?:New York|Brooklyn|Bronx|Queens|Staten Island|Long Island City|Jamaica|Flushing)(?:,\s*(?:New York|NY|N\.Y\.))?\s*(\d{{5}})?)?")
NOT_VENUE = re.compile(r"(available for (public )?inspection|may be obtained|obtain(ed)? (a )?cop|mail(ed)? to|submit|office of|written comments)", re.I)


def address_from_text(body):
    """First street address in the notice that reads as the meeting place, not a mailing or inspection address."""
    for m in ADDR_RE.finditer(body):
        before = body[max(0, m.start() - 160):m.start()]
        if NOT_VENUE.search(before):
            continue
        city = "New York"
        cm = re.search(r"(Brooklyn|Bronx|Queens|Staten Island|Long Island City|Jamaica|Flushing)", m.group(0))
        if cm:
            city = cm.group(1)
        return m.group(1), city, m.group(2) or ""
    return None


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


NOISE = re.compile(r"accommodat|wheelchair|accessib|interpret|testimony|testify|livestream|youtube|microsoft teams|zoom|webex|"
                   r"phone|conference id|e-?mail|register|sign-?up|website|braille|captioning|occupancy|arrive early|rsvp|security|photo id|entry", re.I)


def topic_text(body, ag=""):
    """The notice's agenda wording for topic matching: no links, no attendance or accessibility instructions, and no
    agency names (a lease "for the Department of Parks and Recreation" is not a parks item)."""
    t = re.sub(r"https?://\S+|www\.\S+|\S+@\S+", " ", body)
    t = " ".join(x for x in re.split(r"(?<=[.;])\s+", t) if not NOISE.search(x))
    t = re.sub(r"\b(?:Department|Dept\.?|Office|Mayor's Office) (?:of|for) (?:the )?[A-Z][\w']*(?:,? (?:and |& )?[A-Z][\w']*)*", " ", t)
    for name in {ag, AGENCY.get(ag, ("", ""))[1]} - {""}:
        t = re.sub(re.escape(name), " ", t, flags=re.I)  # "Workforce Development Board" is not a building item
    t = ADDR_RE.sub(" ", t)  # street addresses ("1 Tennis Place") are not topics
    t = re.sub(r"\bthe building located at\b", " ", t, flags=re.I)
    return clean(t)[:6000]


def summary(body, limit=260):
    s = re.sub(r"^NOTICE IS HEREBY GIVEN,?( PURSUANT TO LAW,?)?( THAT)?\s*", "", body, flags=re.I)
    return s if len(s) <= limit else s[:limit].rsplit(" ", 1)[0] + "…"


# ---------------------------------------------------------------------------------------------------------------------
# Plain-language headline (h) and why line, held to the same rules as board meetings (see the weekly task prompt):
# say what is discussed, never what is not; no jargon or agency acronyms in h/why; h under about 8 words.
JARGON = re.compile(r"\b(rezoning|zoning|land use|ulurp|variances?|special permits?|text amendment|mih|udaap|transfer of development rights|"
                    r"landmarks?|quality of life|ibz|sla|dot|hpd|dcp|dob|lpc|bsa|nycha|dcas|ppb|eepc|bers|trs)\b", re.I)
ABSENCE = re.compile(r"no vote|nothing is up for|not up for a vote|informational only|no action|no decision|not permitted", re.I)
BORO = {"Manhattan": "Manhattan", "Brooklyn": "Brooklyn", "Bronx": "the Bronx", "Queens": "Queens", "Staten Island": "Staten Island"}


def _ord(n):
    n = int(n)
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _street(a):
    a = clean(re.split(r"[/,]", a)[0])  # first of several addresses for one lot
    a = a.title() if a.isupper() else a
    a = re.sub(r"\bStreet\b", "St", a); a = re.sub(r"\bAvenue\b", "Ave", a); a = re.sub(r"\bBoulevard\b", "Blvd", a)
    return re.sub(r"^(\d[\d-]*\s+(?:[NSEW]\s+|East\s+|West\s+)?)(\d+)(?=\s+(?:St|Ave|Road|Place|Drive)\b)", lambda m: m.group(1) + _ord(m.group(2)), a)


def _some(xs, n=2):
    xs = list(dict.fromkeys(xs))
    if len(xs) <= n:
        return " and ".join(xs)
    return ", ".join(xs[:n]) + f" and {len(xs) - n} more"


def plain_text(ag, title, body):
    t, b = title.lower(), body
    # Outdoor dining permits (Transportation Department "Dining Out NYC" hearings)
    cafes = re.findall(r"to (?:modify a license issued to )?maintain,? operate,? and use an? (?:[\w-]+ )?(roadway|sidewalk) cafe.*?adjacent to (.+?) in the Borough of (Manhattan|Brooklyn|Bronx|Queens|Staten Island)", b, re.I)
    if "dining out" in t or cafes:
        if cafes:
            n = len(cafes)
            spots = _some([f"{_street(a)} in {BORO[bo]}" for _, a, bo in cafes])
            if n == 1:
                return ("Outdoor dining permit for a restaurant",
                        f"A restaurant asks to run a {cafes[0][0].lower()} cafe at {spots}. Neighbors can testify.")
            return (f"Outdoor dining permits for {n} restaurants",
                    f"Restaurants ask to run sidewalk or street cafes at {spots}. Neighbors can testify on each one.")
        return ("Outdoor dining permits for restaurants",
                "Restaurants ask to run sidewalk or street cafes. The notice lists each location; neighbors can testify.")
    if ag == "Board of Standards and Appeals":
        cases = re.findall(r"PREMISES AFFECTED\W+(.+?),\s*Block.*?Borough of (Manhattan|Brooklyn|Bronx|Queens|Staten Island)", b, re.I)
        spots = _some([f"{_street(a)} in {BORO[bo]}" for a, bo in cases], 1)
        return ("Requests for exceptions to building rules",
                f"Property owners ask the city's appeals board for exceptions to building rules or challenge Buildings Department decisions"
                + (f", including {spots}." if spots else ".") + " Neighbors can testify.")
    if "lease" in t:
        m = re.search(r"Lease\W+(.+?)(?:\s*\(|$)", title, re.I)
        addr = _street(m.group(1)) if m else "a city-leased building"
        u = re.search(r"for the (Department of [A-Z][\w ]+?|[A-Z][\w ]+? Department)(?: of New York City)? to use as an? (\w+)", b)
        who = f" for {u.group(1).replace('Department of Parks and Recreation', 'the Parks Department')} {u.group(2)}s" if u else ""
        return (f"City lease at {addr}", f"The city takes testimony on leasing space at {addr}{who}.".replace("for Department", "for the Department"))
    if re.search(r"civil service|appropriation", t + " " + b, re.I):
        if "cuny" in t + b.lower():
            return ("Changes to CUNY staff job rules",
                    "CUNY's civil service commission takes testimony on proposed changes to the job rules for its civil service staff.")
        return ("Changes to city job titles and hiring lists",
                "The city takes testimony on proposed changes to civil service job titles and the hiring lists that fill them.")
    G = {
        "City Planning Commission": ("Hearing on proposals that change what can be built",
            "The City Planning Commission takes public testimony on proposals that change what can be built on specific sites or across neighborhoods, before it votes."),
        "City Planning": ("Hearing on proposals that change what can be built",
            "City Planning takes public testimony on proposals that change what can be built on specific sites or across neighborhoods."),
        "Landmarks Preservation Commission": ("Hearing on changes to historic buildings",
            "The city's historic preservation commission reviews proposed changes to protected buildings and districts, and anyone can testify."),
        "Public Design Commission": ("Design review for city buildings, parks and art",
            "The Public Design Commission reviews the look of city projects such as parks, buildings and public art, and takes public testimony."),
        "Housing Authority": ("Public housing board meeting",
            "The Housing Authority's board votes on contracts and policies for public housing. Residents and the public can comment on items on its calendar."),
        "Procurement Policy Board": ("Meeting on city contracting rules",
            "The Procurement Policy Board sets the rules the city follows when it buys goods and services."),
        "Equal Employment Practices Commission": ("City workforce fairness commission meeting",
            "The Equal Employment Practices Commission reviews how city agencies meet equal employment rules for their workers."),
        "Comptroller": ("City audit committee meeting",
            "The city's audit committee reviews the annual financial audit and the city's internal controls."),
        "Rent Guidelines Board": ("Rent increases for stabilized apartments",
            "The Rent Guidelines Board sets how much rents can rise on rent-stabilized leases, and tenants and owners can testify."),
        "Parks and Recreation": ("Parks Department public hearing",
            "The Parks Department takes public testimony on the park items in the notice."),
    }
    if ag in ("Teachers' Retirement System", "Board of Education Retirement System", "Police Pension Fund", "Fire Department Pension Fund", "New York City Employees' Retirement System"):
        who = {"Teachers' Retirement System": "teachers'", "Board of Education Retirement System": "school staff"}.get(ag, "city workers'")
        aud = "audit" in t
        return (f"{who[0].upper() + who[1:]} pension fund {'audit committee' if aud else 'board meeting'}",
                f"{'The audit committee reviews the audits and controls of' if aud else 'Trustees oversee investments and benefits for'} the {ag}.")
    if ag in G:
        return G[ag]
    label = AGENCY.get(ag, ("gov", ag))[1]
    return (f"{label} public meeting: agenda not posted yet" if not b else f"{label} public meeting",
            f"A public meeting of the {label}. The City Record notice has the details.")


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
        street = clean(r.get("street_address_1"))
        street2 = clean(r.get("street_address_2"))
        place = clean(r.get("building_name"))
        city, zc = clean(r.get("city")) or "New York", clean(r.get("zip_code"))
        online = not street and bool(ONLINE_RE.search(body))
        if not street and not online:
            a = address_from_text(body)
            if a:
                street, city, zc = a[0], a[1], a[2] or zc
        ll = geocode(f"{street}, {city}, NY {zc}".strip(), cache) if street else None
        title = tidy_title(r.get("short_title", ""))
        h, why = plain_text(ag, title, body)
        for f_ in (h, why):
            if JARGON.search(f_) or ABSENCE.search(f_):
                print(f"WARNING plain-language rule: {f_!r}", file=sys.stderr)
        out.append({"h": h, "why": why,
            "id": r["request_id"], "ag": label, "cat": cat, "kind": r.get("type_of_notice_description", ""),
            "title": title, "d": w[0], "t": w[1],
            "place": place, "addr": ", ".join(x for x in [street, street2, f"{city}, NY {zc}".strip()] if x) if street else "",
            "ll": ll, "online": online, "sum": summary(body) if body else "", "txt": topic_text(title + ". " + body, ag), "src": NOTICE.format(r["request_id"]),
        })
    def mins(t):
        m = re.match(r"(\d+):(\d\d) ([AP])M", t)
        return (int(m.group(1)) % 12 + (12 if m.group(3) == "P" else 0)) * 60 + int(m.group(2)) if m else 24 * 60
    out.sort(key=lambda m: (m["d"], mins(m["t"])))
    json.dump(cache, open(CACHE, "w"), indent=0, sort_keys=True)
    with open(OUT, "w") as f:
        f.write("/* Other NYC government public meetings and hearings, from City Record Online. Generated by tools/gov/fetch.py; do not edit. */\n")
        f.write(f"const GOV_UPDATED={json.dumps(today.isoformat())};\nconst GOV={json.dumps(out, ensure_ascii=False, separators=(',', ':'))};\n")
    print(f"wrote {len(out)} meetings ({sum(1 for m in out if m['ll'])} mapped, {sum(1 for m in out if m['online'])} online) to gov.js")


if __name__ == "__main__":
    main()
