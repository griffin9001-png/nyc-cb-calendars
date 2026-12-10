# Government meetings layer: next steps (for Claude Code)

Goal: show other NYC government public meetings as a separate map layer that can be toggled on and off, so Griffin can see how it looks before it is merged into the main filters. Work on branch `gov-layer`. Do not merge to `main` (pushing to main deploys to Render).

1. Fetch data: `python3 tools/gov/fetch.py`. It reads City Record Online (NYC Open Data dataset dg92-zbpx, section "Public Hearings and Meetings"), skips community boards (already on the map), maps agencies to the app's category codes, geocodes addresses with NYC Planning GeoSearch, and writes `gov.js` (globals `GOV_UPDATED`, `GOV`). Check the output: dates and times parsed from notice text where `event_date` is missing, online meetings flagged, addresses geocoded. Fix the parser where it misreads notices.
2. Load `gov.js` in `src/template.html` after `data.js`, guarded so the page still works if the file is missing. Have `build.js` copy `gov.js` into `public/`.
3. Map layer in its own `<g>` above the community board pins (`gP`): diamond pins in a distinct color (light and dark mode), resized on zoom through a namespaced listener (`zoom.on("zoom.gov", ...)`), same-address meetings offset side by side.
4. Toggle button "Gov meetings" under the "Meeting places / What's discussed" control, off by default, state saved in localStorage inside try/catch. Hide the layer and its popover when it is off.
5. Popover for a gov pin, separate from the existing `#pop`: agency, title, date and time, place and address, short summary, link to the City Record notice, Directions link. Close it on map click and Escape; close `#pop` when it opens. Bottom card on phones (width <= 820px).
6. Legend: when the layer is on, add a "Government meetings" line and "+N online or without an address", which opens those meetings as a list in the popover.
7. Keep the layer independent of the topic, ZIP and board filters for now.
8. Rebuild: `python3 src/build.py && node build.js`, serve `public/` on your machine, check desktop and phone widths in light and dark mode, and show Griffin screenshots.
9. Add a scheduled GitHub Actions workflow (like `.github/workflows/hot-items.yml`) that runs `fetch.py` daily and commits `gov.js` and `tools/gov/geocache.json`. Leave it on this branch until Griffin approves.

Later: City Council hearings need a Legistar API token (requested from the Council); then add NYPD precinct councils, Community Education Councils, MTA and Rent Guidelines Board hearings.
