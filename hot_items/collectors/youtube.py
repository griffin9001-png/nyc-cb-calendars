"""Optional calibration: peak live viewers per board meeting stream (YouTube Data API v3).
Needs YOUTUBE_API_KEY and channel IDs in config/youtube.yaml; stores to state/youtube.json."""
import os
from datetime import timedelta

from ..common import STATE, cfg, iso, now, read_json, write_json
from .base import health

API = "https://www.googleapis.com/youtube/v3"
PATH = os.path.join(STATE, "youtube.json")


def collect(fetcher, check=False):
    key, chans = os.environ.get("YOUTUBE_API_KEY"), (cfg("youtube.yaml") or {}).get("channels") or {}
    if not key:
        return {}, [health("youtube", "skipped", "YOUTUBE_API_KEY not set")]
    if not chans:
        return {}, [health("youtube", "skipped", "no channel IDs in config/youtube.yaml")]
    store, errs = read_json(PATH, {}), []
    after = iso(now() - timedelta(days=3))
    for board, ch in chans.items():
        st, r, note = fetcher.get(f"{API}/search", check_robots=False, params={
            "key": key, "channelId": ch, "type": "video", "order": "date", "publishedAfter": after, "part": "id", "maxResults": 10})
        if st != "ok":
            errs.append(f"{board}: {note}")
            continue
        ids = [x["id"]["videoId"] for x in r.json().get("items", [])]
        if not ids:
            continue
        st, r, note = fetcher.get(f"{API}/videos", check_robots=False, params={
            "key": key, "id": ",".join(ids), "part": "snippet,liveStreamingDetails,statistics"})
        if st != "ok":
            errs.append(f"{board}: {note}")
            continue
        for v in r.json().get("items", []):
            ls = v.get("liveStreamingDetails") or {}
            rec = store.setdefault(v["id"], {"board": board, "title": v["snippet"]["title"],
                                              "date": (ls.get("actualStartTime") or v["snippet"]["publishedAt"])[:10], "peak_live": 0})
            rec["peak_live"] = max(rec["peak_live"], int(ls.get("concurrentViewers") or 0))
            rec["views"] = int(v.get("statistics", {}).get("viewCount") or 0)
    write_json(PATH, store)
    return store, [health("youtube", "error" if errs else "ok", "; ".join(errs[:2]), items=len(store))]
