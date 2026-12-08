"""Mobilize public events near each district with upcoming items. One ZIP query per district."""
from datetime import datetime, timezone

from ..common import cfg, iso
from ..geo import district_at
from .base import health, sig

API = "https://api.mobilize.us/v1/events"


def collect(fetcher, district_codes, max_dist=2, check=False):
    D = cfg("districts.yaml")
    seen, out, errs = set(), [], []
    codes = ["BK1"] if check else sorted(district_codes)
    for c in codes:
        url, params, pages = API, {"zipcode": D[c]["zip"], "max_dist": max_dist, "timeslot_start": "gte_now", "per_page": 100}, 0
        while url and pages < 5:
            st, r, note = fetcher.get(url, check_robots=False, params=params)
            if st != "ok":
                errs.append(f"{c}: {note}")
                break
            d = r.json()
            for e in d.get("data", []):
                if e["id"] in seen or e.get("visibility") != "PUBLIC":
                    continue
                seen.add(e["id"])
                loc = (e.get("location") or {})
                ll = loc.get("location") or {}
                dist = district_at(ll.get("latitude"), ll.get("longitude"))
                zips = {k for k, v in D.items() if loc.get("postal_code") in (v.get("zips") or [])}
                starts = [t["start_date"] for t in e.get("timeslots", [])]
                out.append(sig("mobilize", e.get("browser_url"), e.get("title"), (e.get("summary") or "") + " " + (e.get("description") or ""),
                               iso(datetime.fromtimestamp(int(e.get("created_date") or 0), timezone.utc)),
                               "Mobilize: " + ((e.get("sponsor") or {}).get("name") or "?"),
                               author="mobilize:" + str((e.get("sponsor") or {}).get("id")),
                               districts=sorted({dist} if dist else zips), scope="local",
                               extra={"event_type": e.get("event_type"), "is_full": bool(e.get("is_full")),
                                      "event_start": iso(datetime.fromtimestamp(min(starts), timezone.utc)) if starts else None}))
            url, params, pages = d.get("next"), None, pages + 1
    st = "error" if errs and not out else ("ok" if out else "empty")
    return out, [health("mobilize", st, f"{len(codes)} ZIP queries; {len(errs)} failed" + (f"; first: {errs[0]}" if errs else ""), items=len(out))]
