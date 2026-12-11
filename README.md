# NYC community board calendar feeds

Subscribable calendar (.ics) feeds, one per community board, for the "CommuniTea" page.

- `data.js` holds the meeting data (copied from the page's data file each week).
- `node build.js` writes `public/cal/<BoroCD>.ics` (e.g. `301.ics` for Brooklyn CB1) and `public/index.html`.
- Render deploys this repo as a static site: build command `node build.js`, publish directory `public`.

The meeting finder page lives in `site.html` and is served at the site root, with `data.js` beside it. Feeds are listed at `/cal/`.
Set the Render environment variable `GOATCOUNTER_CODE` (e.g. `communitea`) to turn on GoatCounter visit and event counting.

## Editing the app

- `src/template.html` is the app source. Run `python3 src/build.py` to regenerate `site.html`, then `node build.js` to rebuild `public/`.
- `data.js` holds boards, ZIPs and meetings. Edit it with a node script that loads it through `vm`, changes the objects and writes it back (examples in `src/updates/`).
- Pushing to `main` deploys to Render.

## The tea (monthly digest)

`/tea/` is a separate page (`src/tea.html`, built to `tea.html` by `src/build.py`, served as `public/tea/index.html`) with
the month's local news per community board and topic. It loads `digest.js`.

1. `python -m tools.digest.pull --days 31` reads every enabled feed in `hot_items/config/sources.yaml`, paging back through
   WordPress feeds to cover the month, tags each story with topics (data.js INTERESTS) and districts (board mentions,
   geocoded addresses, neighborhood names, single-district outlets) and writes `data/digest_raw.json`.
   `--offline` re-tags the last pull from `tools/digest/raw_cache.json` (not committed).
2. Write the synthesis (`tools/digest/draft_<month>.py`: per district, topic, headline, summary, source ids).
3. `python -m tools.digest.publish --draft draft_<month>` writes `digest.js`; then build and push.

Analytics: set `GOATCOUNTER_CODE` on Render; `build.js` turns on page views and events on both pages.
