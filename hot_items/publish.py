"""Writes data/hot_items.json and data/watchlist.json for the site."""
import os

from .common import DATA, iso, now, write_json


def write(scored, watch, at=None):
    items = []
    for it, res in scored:
        if not res["level"]:
            continue
        items.append({
            "item_id": it["item_id"], "board": it["board"], "cb": it["cb"], "meeting_date": it["meeting_date"],
            "time": it.get("time"), "committee": it["committee"], "title": it["title"], "level": res["level"],
            "label": "High public interest" if res["level"] == "hot" else "Rising interest",
            "score": res["score"], "components": res["components"], "reasons": res["reasons"],
            "context": it.get("context311") or {"311_spike": False}, "signal_count": res["signal_count"],
            "source_types": res["source_types"], "src": it.get("src"),
        })
    items.sort(key=lambda x: (x["level"] != "hot", x["meeting_date"], -x["score"]))
    t = iso(at or now())
    write_json(os.path.join(DATA, "hot_items.json"), {"generated_at": t, "items": items})
    write_json(os.path.join(DATA, "watchlist.json"), {"generated_at": t, "items": watch[:20]})
    return items
