# Hot items

A daily GitHub Actions job (`.github/workflows/hot-items.yml`, 6:17 AM ET) flags upcoming community board agenda
items drawing unusual public attention. It writes `data/hot_items.json`, which `build.js` copies into the site (the page falls back to the raw GitHub URL
when served elsewhere). The site shows only items tied to a specific agenda item at a specific board meeting.
`data/watchlist.json` (place names rising with no agenda item yet, tied to a district) is for internal review only and
is not shown on the site.

```
python -m hot_items.run            # collect, match, score, publish
python -m hot_items.run --check    # hit every source once; writes state/feed_health.json
python -m hot_items.run --offline  # rematch and rescore from state/ only
python -m hot_items.backtest --all # replay labeled cases + every item in the same weeks; writes backtest_report.md
python -m unittest discover -s hot_items/tests -t .
```

Manual runs: Actions, "Hot items", Run workflow, mode run | check | backtest.

## How it works

1. **Agenda items** come from `data.js` (one record per `items[]` line), kept in `state/agenda.json` for 60 days.
2. **Term sets** (`terms.py`): place names (street suffix patterns, `DeKalb/Lafayette` intersections, `config/aliases.yaml`)
   and project nouns (`config/item_types.yaml`, high and medium levels only).
3. **Collectors**: news RSS (`config/sources.yaml`, built from the source sheet), Bluesky search (2 to 4 queries per item
   in the next 21 days), Mobilize (one ZIP per district), petitions (Change.org and Action Network links found in other
   signals; `c.org` short links resolved), 311 (context only), Reddit RSS, YouTube (optional).
4. **Matching** (`match.py`): a signal attaches to at most one item. It must name one of the item's places and be about
   that kind of item (a project noun or a board mention), with geography: a local outlet for that district, the
   district's neighborhood, a board mention, or two of the item's places together. Citywide outlets and social posts
   need a full place name (not just a one-word stem) unless NYC context or co-occurring places make it specific.
5. **Scoring** (`score.py`, weights in `config/scoring.yaml`): mobilization 25, source diversity 20, volume 20 (normalized
   by the district's 90-day median), velocity 15, petition momentum 10, item-type baseline 10. Hot at 60, Warming at 40.
   A Hot item stays Hot through its meeting while it holds at Warming or above. Nothing is flagged on fewer than
   3 matched signals from 2 distinct outlets or accounts.
6. **Neutrality**: no stance is recorded. Labels are "High public interest" / "Rising interest". Reason links come from
   coverage and discussion by distinct authors; call-to-action posts, organizer events and petitions are counted but
   never linked.

## State (committed by the workflow)

| File | Contents |
|---|---|
| `state/signals.jsonl` | Matched signals for 30 days; unmatched ones for 8 days (trimmed), for late-posting agendas and the watchlist |
| `state/petitions.json` | Petition URL → daily signature counts |
| `state/feed_health.json` | Last result and last success per source |
| `state/district_volume.json` | Daily matched volume per district (90 days) |
| `state/levels.json` | Last Hot date per item (hysteresis) |
| `state/http_cache.json` | ETag / Last-Modified per feed |

## Source status (first check, Dec 8 2026, from a cloud container)

40 of 51 enabled feeds returned items, including THE CITY, Gothamist, Brooklyn Paper and SILive. Failing: Hell Gate and
Crain's (404/403), NY Daily News, The Real Deal, Brooklyn Eagle, Staten Islander (403), Red Hook Star-Revue (404),
Town & Village (no response). Bluesky search works without login. Reddit's robots.txt disallows all paths, so the Reddit
collector logs `robots` and collects nothing. Change.org petition pages are allowed by its robots.txt.
The first Actions run must confirm these from GitHub's network: run mode `check`.

## Backtest (Dec 8 2026)

- DeKalb/Lafayette bike lane, BK3, Dec 7: Hot from Nov 25 (needed by Dec 4). PASS.
- McCarren Park, BK1: skipped. The meeting date is unconfirmed; fill `meeting_date` in `config/backtest_cases.yaml`.
- Citywide: at most 1 item Hot on any day (limit 10). Only Dec 1 to 7 items were replayable: `data.js` history starts there.
