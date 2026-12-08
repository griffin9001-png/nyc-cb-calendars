# Parks layer

`src/parks.json` holds the parks that read as real places on the map: NYC Parks properties of 1.5 acres or
more that are parks, playgrounds, fields, nature areas, waterfront or historic-house parks, plus every
NY State park in the city (Marsha P. Johnson, Gantry Plaza, Shirley Chisholm, Hudson River Park,
Riverbank, Roberto Clemente, Bayswater Point, Four Freedoms, Clay Pit Ponds).
Left out: community gardens, triangles and plazas, malls and medians, schoolyards (jointly operated
playgrounds), cemeteries, lots, buildings and anything under 1.5 acres. Federal land (Gateway) is left out
because its boundary takes in open water.

State park boundaries run out to the pierhead line, so they are clipped to the land outline of the
community districts. Rings are simplified to about 4 m and pieces under 150 m² are dropped.
Format: `[[name, acres, [ring, ...]], ...]`, each ring a DEC5 delta string as in `src/st_cscl.json`.

Rebuild:

    curl -o all.json 'https://data.cityofnewyork.us/resource/enfh-gkve.json?$select=signname,typecategory,acres,multipolygon,gispropnum,retired&$limit=5000'
    curl -o state.geojson 'https://services.arcgis.com/1xFZPtKn1wKC6POA/arcgis/rest/services/NY_State_Park_Properties/FeatureServer/0/query?where=1%3D1&geometry=-74.26,40.49,-73.70,40.92&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&outSR=4326&f=geojson'
    python3 tools/parks/build.py all.json state.geojson
    cd src && python3 build.py && cd .. && node build.js
