# NYC community board calendar feeds

Subscribable calendar (.ics) feeds, one per community board, for the "Find your NYC Community Board Meeting" page.

- `data.js` holds the meeting data (copied from the page's data file each week).
- `node build.js` writes `public/cal/<BoroCD>.ics` (e.g. `301.ics` for Brooklyn CB1) and `public/index.html`.
- Render deploys this repo as a static site: build command `node build.js`, publish directory `public`.

The meeting finder page lives in `site.html` and is served at the site root, with `data.js` beside it. Feeds are listed at `/cal/`.
Set the Render environment variable `GOATCOUNTER_CODE` (e.g. `nycboards`) to turn on GoatCounter visit counting.
