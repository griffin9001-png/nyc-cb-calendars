"""Replays each day from 21 days before each labeled meeting, using only signals dated on or before that day.

  python -m hot_items.backtest              positives only
  python -m hot_items.backtest --all        also replay every data.js item in the same weeks (citywide Hot count)

Bluesky search supports until/since, so its history is real. RSS only carries what feeds still list, Mobilize only
returns future events and petitions have no count history: the report says which components had history.
Writes hot_items/backtest_report.md."""
import argparse, os
from datetime import date, datetime, timedelta, timezone

from . import match as M, score as S, store
from .collectors import agenda, bluesky, rss
from .common import NY, ROOT, Fetcher, cb_of, cfg


def replay_days(md, n=21):
    return [md - timedelta(days=k) for k in range(n, -1, -1)]


def at_of(d):
    return datetime(d.year, d.month, d.day, 6, 17, tzinfo=NY).astimezone(timezone.utc)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args(argv)
    C, f = cfg("scoring.yaml"), Fetcher(delay=1.0)
    cases = []
    for c in cfg("backtest_cases.yaml")["positives"]:
        if not c.get("meeting_date"):
            print(f"skip {c['item_id']}: no meeting date")
            continue
        cases.append(dict(c, cb=cb_of(c["board"]), kw=c.get("kw", []), generic=False))
    items = list(cases)
    if a.all:
        lo = min(date.fromisoformat(c["meeting_date"]) for c in cases) - timedelta(days=21)
        hi = max(date.fromisoformat(c["meeting_date"]) for c in cases)
        seen = {}
        for it in agenda.from_git(lo.isoformat()) + agenda.collect():
            if lo.isoformat() <= it["meeting_date"] <= hi.isoformat():
                seen[it["item_id"]] = it
        items += list(seen.values())
    M.prepare(items)
    items = [it for it in items if M.matchable(it)]
    print(f"{len(items)} items to replay")

    # Signal pool: historical Bluesky per item + whatever RSS and the live store hold now
    pool = store.load_signals()
    health = []
    for it in items:
        md = date.fromisoformat(it["meeting_date"])
        sigs, h = bluesky.collect(f, [it], since=f"{(md - timedelta(days=C['history_days'])).isoformat()}T00:00:00Z",
                                  until=f"{(md + timedelta(days=1)).isoformat()}T00:00:00Z")
        store.merge(pool, sigs)
        health += h
    news, h = rss.collect(f)
    store.merge(pool, news)
    hist, h = rss.search(f, [it for it in items if it in cases], max_requests=60)
    store.merge(pool, hist)
    from .collectors import petitions
    store.merge(pool, petitions.collect(f, list(pool.values()))[0])
    sigs = list(pool.values())
    if os.environ.get("HOT_POOL_DUMP"):
        import json
        with open(os.environ["HOT_POOL_DUMP"], "w") as fh:
            json.dump(sigs, fh)

    lines = ["# Backtest report", "", f"Run {datetime.now(NY):%Y-%m-%d %H:%M} ET. {len(items)} items, {len(sigs)} signals in the pool.", "",
             "History available: Bluesky (search with until), WordPress feed search (older news), RSS (only items feeds still list), store (signals collected by daily runs). "
             "Mobilize (future events only) and petition counts (no history) contribute only from daily runs.", ""]
    ok_all = True
    hot_by_day = {}
    for c in cases:
        md = date.fromisoformat(c["meeting_date"])
        need = date.fromisoformat(c["hot_by"]) if c.get("hot_by") else md - timedelta(days=3)
        lines += [f"## {c['board']} {c['meeting_date']}: {c['title']}", "", "| Day | Score | Level | Signals | Components |", "|---|---|---|---|---|"]
        first_hot, levels = None, {}
        for d in replay_days(md):
            at = at_of(d)
            by = M.match(sigs, items, at=at, history_days=C["history_days"])
            r = S.sticky(S.score(c, by.get(c["item_id"], []), at, None, C), c["item_id"], at, levels, C)
            if r["level"] == "hot" and not first_hot:
                first_hot = d
            comps = ", ".join(f"{k} {v:g}" for k, v in r["components"].items() if v)
            lines.append(f"| {d} | {r['score']} | {r['level'] or ''}{' (held)' if r.get('held') else ''} | {r['signal_count']} | {comps} |")
        passed = bool(first_hot and first_hot <= need)
        ok_all &= passed
        lines += ["", f"First Hot: {first_hot or 'never'}; needed by {need}: **{'PASS' if passed else 'FAIL'}**", ""]
        print(f"{c['item_id']}: first hot {first_hot}, needed {need}: {'PASS' if passed else 'FAIL'}")

    if a.all:
        days = sorted({d for c in cases for d in replay_days(date.fromisoformat(c["meeting_date"]))})
        worst, low, levels = 0, [], {}
        for d in days:
            at = at_of(d)
            by = M.match(sigs, items, at=at, history_days=C["history_days"])
            hot = []
            for it in items:
                md = date.fromisoformat(it["meeting_date"])
                if d <= md <= d + timedelta(days=C["lookahead_days"]):
                    r = S.sticky(S.score(it, by.get(it["item_id"], []), at, None, C), it["item_id"], at, levels, C)
                    if r["level"] == "hot":
                        hot.append((r["score"], it, by.get(it["item_id"], [])))
            hot_by_day[d] = len(hot)
            worst = max(worst, len(hot))
            low += hot
        low = sorted({id(x[1]): x for x in low}.values(), key=lambda x: x[0])[:10]
        lines += ["## Citywide Hot count", "", f"Most items Hot on one day: {worst} (limit 10): **{'PASS' if worst <= 10 else 'FAIL'}**", "",
                  "## Spot-check: 10 lowest-scoring Hot items", "", "Mark each match true or false by hand; fewer than 3 false passes.", ""]
        for sc, it, ss in low:
            lines.append(f"- {sc} {it['board']} {it['meeting_date']} {it['title'][:90]}")
            for s in ss[:3]:
                lines.append(f"    - [{s['type']}] {(s['title'] or s['text'])[:100]} ({s['url']})")
        ok_all &= worst <= 10
    with open(os.path.join(ROOT, "backtest_report.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    f.save()
    print("report: hot_items/backtest_report.md")
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
