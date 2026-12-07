# Street layer

`src/st_cscl.json` holds the map's street lines: `[name, isHighway, [polyline, ...]]`, each polyline
delta-encoded integers at 1e-5 degrees (about 1 m).

The set of streets is the original curated list in `src/st_all5.json` (499 named streets and highways).
Their geometry comes from the NYC Street Centerline (CSCL) on NYC Open Data (dataset `inkn-q76z`):
same-name segments near each original line are joined, parallel carriageways of divided roads are
collapsed to one, ends within 60 m are joined, and lines are simplified to 2.5 m.
Three streets with no CSCL match keep their original lines.

Rebuild (needs Python with shapely):

```bash
mkdir -p /tmp/cscl && cd /tmp/cscl
for off in 0 50000 100000; do
  curl -s -o part$off.json "https://data.cityofnewyork.us/resource/inkn-q76z.json?\$select=the_geom,full_street_name,stname_label,boroughcode,rw_type,status&\$where=rw_type%20in('1','2','3','4')&\$order=objectid&\$limit=50000&\$offset=$off"
done
python3 /path/to/repo/tools/streets/rebuild.py /path/to/repo/src/st_all5.json /path/to/repo/src/st_cscl.json
```

Then rebuild the page: `cd src && python3 build.py && cd .. && node build.js`.
