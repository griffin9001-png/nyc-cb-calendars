"""Rolling signal store (state/signals.jsonl), feed health and per-district daily volume."""
import json, os
from datetime import timedelta

from .common import STATE, iso, now, parse_iso, read_json, write_json, today_ny

SIGNALS = os.path.join(STATE, "signals.jsonl")
HEALTH = os.path.join(STATE, "feed_health.json")
DVOL = os.path.join(STATE, "district_volume.json")
UNMATCHED_TEXT = 600


def load_signals():
    out = {}
    if os.path.exists(SIGNALS):
        with open(SIGNALS) as f:
            for line in f:
                if line.strip():
                    s = json.loads(line)
                    out[s["id"]] = s
    return out


def merge(store, new):
    """New signals join the store; a repeat keeps its first collected_at and takes fresh engagement/text."""
    for s in new:
        old = store.get(s["id"])
        if old:
            s["collected_at"] = old["collected_at"]
            s["published"] = old.get("published") or s.get("published")
        store[s["id"]] = s
    return store


def save_signals(store, history_days=30, unmatched_days=8):
    """Matched signals are kept history_days; unmatched ones unmatched_days with trimmed text."""
    t = now()
    keep = []
    for s in store.values():
        if s["type"] == "petition":
            keep.append(s)
            continue
        pub = parse_iso(s.get("published") or s["collected_at"])
        age = (t - pub).days
        if s.get("item") and age <= history_days:
            keep.append(s)
        elif not s.get("item") and age <= unmatched_days:
            s = dict(s, text=s["text"][:UNMATCHED_TEXT])
            keep.append(s)
    keep.sort(key=lambda s: (s.get("published") or "", s["id"]))
    os.makedirs(STATE, exist_ok=True)
    with open(SIGNALS + ".tmp", "w") as f:
        for s in keep:
            f.write(json.dumps({k: v for k, v in s.items() if not k.startswith("_")}, ensure_ascii=False, sort_keys=True) + "\n")
    os.replace(SIGNALS + ".tmp", SIGNALS)
    return len(keep)


def update_health(entries):
    h = read_json(HEALTH, {})
    for e in entries:
        prev = h.get(e["source"], {})
        e["last_success"] = e["checked_at"] if e["status"] == "ok" else prev.get("last_success")
        e["first_checked"] = prev.get("first_checked") or e["checked_at"]
        h[e["source"]] = e
    write_json(HEALTH, dict(sorted(h.items())))
    return h


def update_district_volume(by_item, items_by_id, at=None, days=90):
    """Records today's matched signal count per district (used to normalize volume)."""
    from .score import _w
    dv = read_json(DVOL, {})
    day = today_ny(at).isoformat()
    tot = {}
    for iid, sigs in by_item.items():
        b = items_by_id[iid]["board"]
        tot[b] = tot.get(b, 0) + sum(_w(s) for s in sigs if (s.get("published") or "")[:10] == day)
    for b, v in tot.items():
        dv.setdefault(b, {})[day] = round(v, 2)
    cut = (today_ny(at) - timedelta(days=days)).isoformat()
    dv = {b: {d: v for d, v in x.items() if d >= cut} for b, x in dv.items()}
    write_json(DVOL, dv, indent=0)
    return dv
