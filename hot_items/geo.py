"""Point-in-district lookup over config/districts.geojson (shapely)."""
import json, os

from shapely.geometry import Point, shape
from shapely.strtree import STRtree

from .common import CONFIG

_T = None


def _tree():
    global _T
    if _T is None:
        with open(os.path.join(CONFIG, "districts.geojson")) as f:
            fs = json.load(f)["features"]
        geoms = [shape(x["geometry"]).buffer(0) for x in fs]
        _T = (STRtree(geoms), geoms, [x["properties"]["code"] for x in fs])
    return _T


def district_at(lat, lon):
    try:
        lat, lon = float(lat), float(lon)
    except (TypeError, ValueError):
        return None
    tree, geoms, codes = _tree()
    p = Point(lon, lat)
    for i in tree.query(p):
        if geoms[i].contains(p):
            return codes[i]
    return None
