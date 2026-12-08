"""Heat score (0-100) from six components, plus the top three reasons with links."""
import math
from datetime import timedelta
from statistics import median

from .common import cfg, norm, parse_iso

TYPES = ("news", "bluesky", "reddit", "mobilize", "petition")


def _cta(s, phrases):
    if s["type"] == "mobilize":
        return True
    tn = norm(s["title"] + " " + s["text"])
    return any(p in tn for p in phrases)


def _w(s):
    e = s.get("engagement") or {}
    return 1 + math.log(1 + e.get("likes", 0) + 2 * e.get("reposts", 0) + e.get("replies", 0))


def _vol(sigs, cap):
    per = {}
    for s in sigs:
        per[s["author"]] = per.get(s["author"], 0) + _w(s)
    return sum(min(v, cap) for v in per.values())


def district_median(daily, at, days=90, window=7):
    """Median 7-day matched volume for a district over the prior `days` (floor 1). daily = {YYYY-MM-DD: volume}."""
    end = at.date()
    sums = []
    for k in range(window, days + 1, window):
        lo, hi = end - timedelta(days=k), end - timedelta(days=k - window)
        sums.append(sum(v for d, v in daily.items() if lo.isoformat() < d <= hi.isoformat()))
    sums = [x for x in sums]
    return max(1.0, median(sums)) if sums else 1.0


def sticky(res, item_id, at, levels, C):
    """Hot stays Hot through its meeting while the score holds at Warming or above.
    levels = {item_id: last date it was Hot}; updated in place."""
    day = at.date().isoformat()
    if res["level"] == "hot":
        levels[item_id] = day
    elif res["level"] == "warming" and item_id in levels:
        res["level"], res["held"] = "hot", levels[item_id]
    return res


def score(item, sigs, at, dist_daily=None, C=None):
    C = C or cfg("scoring.yaml")
    W, phrases = C["weights"], [" " + norm(p).strip() + " " for p in cfg("mobilization.yaml")["phrases"]]
    sigs = [s for s in sigs if s.get("published") and parse_iso(s["published"]) <= at]
    win = lambda d: [s for s in sigs if parse_iso(s["published"]) > at - timedelta(days=d)]
    comp, facts = {}, []

    # Mobilization: call-to-action posts + organizer events (each event = 3 posts), last 14 days
    mob = win(14)
    ctas = [s for s in mob if s["type"] != "mobilize" and s["type"] != "petition" and _cta(s, phrases)]
    evs = [s for s in mob if s["type"] == "mobilize"]
    units = len(ctas) + C["mobilization"]["mobilize_event"] * len(evs)
    comp["mobilization"] = W["mobilization"] * min(1, units / C["mobilization"]["full_at"])
    orgs = len({s["author"] for s in ctas + evs})
    if units:
        facts.append(("mobilization", f"{len(ctas) + len(evs)} call{'s' if len(ctas) + len(evs) != 1 else ''} to attend from {orgs} organizer{'s' if orgs != 1 else ''}", []))

    # Source diversity
    types = sorted({s["type"] for s in sigs if s["type"] in TYPES})
    comp["diversity"] = W["diversity"] * min(len(types), C["diversity"]["full_at"]) / C["diversity"]["full_at"]

    # Volume, normalized by the district's usual volume
    V = C["volume"]
    recent = win(V["window_days"])
    vol = _vol(recent, V["per_source_cap"])
    med = district_median(dist_daily or {}, at, V["median_days"], V["window_days"])
    ratio = vol / med
    comp["volume"] = W["volume"] * min(1, math.log(1 + ratio) / math.log(1 + V["full_at_ratio"])) if vol else 0
    news = [s for s in recent if s["type"] == "news"]
    outlets = sorted({s["outlet"] for s in news})
    if outlets:
        facts.append(("volume", f"Covered by {len(outlets)} outlet{'s' if len(outlets) != 1 else ''} this week",
                      _spread(news)))
    social = [s for s in recent if s["type"] in ("bluesky", "reddit")]
    if social:
        facts.append(("volume", f"{len(social)} social post{'s' if len(social) != 1 else ''} this week from {len({s['author'] for s in social})} accounts",
                      _spread(social)))

    # Velocity: last 3 days vs the 7 days before
    Vc = C["velocity"]
    r = [s for s in sigs if parse_iso(s["published"]) > at - timedelta(days=Vc["recent_days"])]
    p = [s for s in sigs if at - timedelta(days=Vc["recent_days"] + Vc["prior_days"]) < parse_iso(s["published"]) <= at - timedelta(days=Vc["recent_days"])]
    rr, pr = len(r) / Vc["recent_days"], max(len(p), 1) / Vc["prior_days"]
    vel = (rr / pr - 1) / (Vc["full_at_ratio"] - 1) if len(r) >= Vc["min_recent"] else 0
    comp["velocity"] = W["velocity"] * max(0, min(1, vel))
    if comp["velocity"] > 0:
        facts.append(("velocity", f"{len(r)} new mentions in the last {Vc['recent_days']} days, up from {len(p)} in the {Vc['prior_days']} days before", _spread(r)))

    # Petition momentum
    best_spd, best = 0, None
    for s in [s for s in sigs if s["type"] == "petition"]:
        cs = sorted((d, n) for d, n in (s.get("counts") or {}).items() if d <= at.date().isoformat())
        cs = [x for x in cs if x[0] > (at - timedelta(days=7)).date().isoformat()]
        if len(cs) >= 2:
            from datetime import date
            days = (date.fromisoformat(cs[-1][0]) - date.fromisoformat(cs[0][0])).days or 1
            spd = (cs[-1][1] - cs[0][1]) / days
            if spd > best_spd:
                best_spd, best = spd, s
    pc = C["petition"]
    credit = min(1, best_spd / pc["full_at_per_day"]) + (pc["local_badge_bonus"] if best and best.get("local_badge") else 0)
    comp["petition"] = W["petition"] * min(1, credit)
    if best_spd >= 1:
        facts.append(("petition", f"Petition gaining {round(best_spd):,} signatures a day", [best["url"]]))

    # Baseline by item type
    comp["baseline"] = W["baseline"] * C["baseline"][item["terms"]["level"]]

    comp = {k: round(v, 1) for k, v in comp.items()}
    total = round(min(100, sum(comp.values())))
    lv = C["levels"]
    level = "hot" if total >= lv["hot"] else "warming" if total >= lv["warming"] else None
    # Never flag an item on thin evidence: at least 3 matched signals from 2+ distinct authors/outlets
    if len(sigs) < C.get("min_signals", 3) or len({x["author"] for x in sigs}) < C.get("min_authors", 2):
        level = None
    if len(types) >= 3:
        facts.append(("diversity", f"Discussed across {len(types)} kinds of sources ({', '.join(types)})", []))
    order = sorted(facts, key=lambda f: -comp.get(f[0], 0))
    reasons = [{"text": t, "links": l[:3]} for _, t, l in order[:3]]
    return {"score": total, "level": level, "components": comp, "reasons": reasons, "signal_count": len(sigs),
            "source_types": types}


def _spread(sigs, n=3):
    """Links from distinct authors, news first, so no single voice or side fills the list.
    Call-to-action posts are never linked directly (neutrality rule): coverage and discussion only."""
    phr = None
    out, seen = [], set()
    for s in sorted(sigs, key=lambda s: (s["type"] != "news", -(s.get("engagement") or {}).get("likes", 0))):
        if s["type"] in ("mobilize", "petition") or s["author"] in seen or not s.get("url"):
            continue
        if phr is None:
            phr = [" " + norm(p).strip() + " " for p in cfg("mobilization.yaml")["phrases"]]
        if _cta(s, phr):
            continue
        seen.add(s["author"])
        out.append(s["url"])
        if len(out) == n:
            break
    return out
