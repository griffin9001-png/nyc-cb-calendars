"""Daily entry point.

  python -m hot_items.run            collect, match, score, publish
  python -m hot_items.run --check    hit every source once and write state/feed_health.json only
  python -m hot_items.run --offline  skip collection; rematch and rescore from state/
"""
import argparse, json, os, sys, time
from datetime import date, timedelta

from . import match as M, publish, score as S, store
from .collectors import agenda, bluesky, mobilize, nyc311, petitions, reddit_rss, rss, youtube
from .common import STATE, Fetcher, cfg, now, read_json, today_ny, write_json


def upcoming(items, at, days):
    t0 = today_ny(at)
    return [it for it in items if t0 <= date.fromisoformat(it["meeting_date"]) <= t0 + timedelta(days=days)]


def safe(name, fn, health, *a, **kw):
    """One failing source never fails the run."""
    try:
        out, h = fn(*a, **kw)
        health += h
        return out
    except Exception as e:  # noqa: BLE001
        from .collectors.base import health as H
        health.append(H(name, "error", f"{type(e).__name__}: {e}"[:300]))
        print(f"[{name}] failed: {e}", file=sys.stderr)
        return {} if name == "nyc311" else []


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args(argv)
    t0, C, at = time.time(), cfg("scoring.yaml"), now()
    items = M.prepare(agenda.collect())
    up = [it for it in upcoming(items, at, C["lookahead_days"]) if M.matchable(it)]
    print(f"{len(items)} agenda items on record; {len(up)} upcoming with place names")
    f, health, new, ctx = Fetcher(), [], [], {}

    if a.check:
        for name, fn, args in [("rss", rss.collect, (f,)), ("bluesky", bluesky.collect, (f, up)),
                               ("mobilize", mobilize.collect, (f, [])), ("reddit", reddit_rss.collect, (f,)),
                               ("petitions", petitions.collect, (f, [])), ("nyc311", nyc311.collect, (f, up)),
                               ("youtube", youtube.collect, (f,))]:
            safe(name, fn, health, *args, check=True)
        h = store.update_health(health)
        f.save()
        for e in health:
            print(f"{e['status']:9} {e['source']:42} {e['items']:>4}  {e['note']}")
        print(f"check done in {time.time() - t0:.0f}s; {sum(e['status'] == 'ok' for e in health)}/{len(health)} ok")
        return 0

    sigs = store.load_signals()
    if not a.offline:
        new += safe("rss", rss.collect, health, f)
        new += safe("bluesky", bluesky.collect, health, f, up, since=(at - timedelta(days=C["history_days"])).strftime("%Y-%m-%dT%H:%M:%SZ"))
        new += safe("mobilize", mobilize.collect, health, f, {it["board"] for it in up})
        new += safe("reddit", reddit_rss.collect, health, f)
        store.merge(sigs, new)
        store.merge(sigs, safe("petitions", petitions.collect, health, f, list(sigs.values())))
        ctx = safe("nyc311", nyc311.collect, health, f, up)
        safe("youtube", youtube.collect, health, f)
        store.update_health(health)
        f.save()
        if os.environ.get("HOT_RAW_DUMP"):
            with open(os.environ["HOT_RAW_DUMP"], "w") as fh:
                json.dump(list(sigs.values()), fh)
    elif os.environ.get("HOT_RAW_LOAD"):
        with open(os.environ["HOT_RAW_LOAD"]) as fh:
            store.merge(sigs, json.load(fh))

    all_sigs = list(sigs.values())
    by_item = M.match(all_sigs, items, at=at, history_days=C["history_days"])
    byid = {it["item_id"]: it for it in items}
    dv = store.update_district_volume(by_item, byid, at)
    scored, lv_path = [], os.path.join(STATE, "levels.json")
    levels = read_json(lv_path, {})
    for it in up:
        it["context311"] = ctx.get(it["item_id"])
        r = S.score(it, by_item.get(it["item_id"], []), at, dv.get(it["board"]), C)
        scored.append((it, S.sticky(r, it["item_id"], at, levels, C)))
    live = {it["item_id"] for it in up}
    write_json(lv_path, {k: v for k, v in levels.items() if k in live})
    recent = [s for s in all_sigs if s.get("published") and s["published"] >= (at - timedelta(days=7)).strftime("%Y-%m-%d")]
    watch = M.unmatched_places(recent, up)
    out = publish.write(scored, watch, at)
    kept = store.save_signals(sigs, C["history_days"])
    agenda.prune()
    print(f"{len(new)} new signals; {sum(len(v) for v in by_item.values())} matched; {kept} kept; "
          f"{sum(x['level'] == 'hot' for x in out)} hot, {sum(x['level'] == 'warming' for x in out)} warming; "
          f"{len(watch)} watchlist; {time.time() - t0:.0f}s")
    for x in out[:10]:
        print(f"  {x['level']:7} {x['score']:3} {x['board']:5} {x['meeting_date']} {x['title'][:70]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
