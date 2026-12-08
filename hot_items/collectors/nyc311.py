"""311 complaint spikes per board, shown as context on items (not scored)."""
from datetime import timedelta

from ..common import BORO_NAME, cfg, iso, now
from .base import health

API = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"


def board_label(cb):
    return f"{cb % 100:02d} {BORO_NAME[cb // 100].upper()}"


def types_for(nouns, mapping):
    out = set()
    for n in nouns:
        out |= set(mapping.get(n, []))
    return sorted(out)


def collect(fetcher, items, check=False):
    mapping = cfg("nyc311.yaml")["types"]
    t = now()
    recent, prior = iso(t - timedelta(days=14))[:19], iso(t - timedelta(days=104))[:19]
    groups = {}
    for it in items:
        ts = types_for(it["terms"]["nouns"], mapping)
        if ts:
            groups.setdefault((it["cb"], tuple(ts)), []).append(it["item_id"])
    if check:
        groups = dict(list(groups.items())[:1]) or {(301, ("Noise - Commercial",)): []}
    ctx, errs = {}, []
    for (cb, ts), ids in groups.items():
        tl = ",".join("'" + x.replace("'", "''") + "'" for x in ts)
        where = f"community_board='{board_label(cb)}' AND complaint_type in ({tl}) AND created_date>'{prior}'"
        q = {"$select": f"sum(case(created_date>'{recent}',1,true,0)) as recent, count(*) as total", "$where": where}
        st, r, note = fetcher.get(API, check_robots=False, params=q)
        if st != "ok":
            errs.append(note)
            continue
        row = (r.json() or [{}])[0]
        rec, tot = int(float(row.get("recent") or 0)), int(float(row.get("total") or 0))
        pri = max(tot - rec, 0)
        rate_r, rate_p = rec / 14, pri / 90
        spike = rec >= 10 and rate_r > 2 * max(rate_p, 0.05)
        for i in ids:
            ctx[i] = {"311_spike": spike, "311_recent_14d": rec, "311_prior_daily": round(rate_p, 2), "311_types": list(ts)}
    st = "error" if errs and not ctx else "ok"
    return ctx, [health("nyc311", st, f"{len(groups)} board queries; {len(errs)} failed" + (f"; first: {errs[0]}" if errs else ""), items=len(ctx))]
