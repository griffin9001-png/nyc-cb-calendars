# Parks layer

`src/parks.json` holds every NYC Parks property that reads as a park on the map (parks, playgrounds,
gardens, fields, nature areas, plazas and triangles, malls, waterfront and historic-house parks).
Medians, parkways, cemeteries, lots and buildings are left out.

Source: NYC Parks Properties, NYC Open Data `enfh-gkve`. Rings are simplified to about 4 m and
pieces under 150 m² are dropped. Format: `[[name, acres, [ring, ...]], ...]`, each ring a
DEC5 delta string as in `src/st_cscl.json`. Largest parks first.

Rebuild:

    curl -o all.json 'https://data.cityofnewyork.us/resource/enfh-gkve.json?$select=signname,typecategory,acres,multipolygon,gispropnum,retired&$limit=5000'
    python3 tools/parks/build.py all.json
    cd src && python3 build.py && cd .. && node build.js
