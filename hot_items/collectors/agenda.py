"""Agenda items from the existing NYCivic data file (data.js), plus a persistent history
so past items stay available to matching and the backtest after data.js drops them."""
import json, os, re, subprocess
from datetime import date

from ..common import REPO, STATE, code, read_json, write_json, today_ny, iso, now

HIST = os.path.join(STATE, "agenda.json")
GENERIC = re.compile(r"^(regular )?(monthly )?(full )?(general )?board (meeting|vote)|^public (hearing|session)$|^(committee|monthly) meeting$|^agenda not posted", re.I)


def load_datajs(path=None):
    path = path or os.path.join(REPO, "data.js")
    js = ("const fs=require('fs'),vm=require('vm');"
          "const D=vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8')+';({UPDATED,BOARDS,MEETINGS})');"
          "process.stdout.write(JSON.stringify(D))")
    out = subprocess.run(["node", "-e", js, path], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def slug(s, n=24):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")[:n].strip("-") or "meeting"


def items_from(D):
    """One record per agenda item line. Meetings with no item lines contribute their headline."""
    out = []
    for m in D["MEETINGS"]:
        lines = [x for x in (m.get("items") or []) if x and x.strip()]
        if not lines and m.get("h") and "not posted" not in m["h"].lower():
            lines = [m["h"]]
        c = code(m["cb"])
        for i, line in enumerate(lines, 1):
            out.append({
                "item_id": f"{c.lower()}-{m['d']}-{slug(m.get('title'))}-{i:02d}",
                "board": c, "cb": m["cb"], "meeting_date": m["d"], "time": m.get("t"),
                "committee": m.get("title") or "", "title": line.strip(),
                "context": " ".join([m.get("title") or "", m.get("h") or ""]),
                "kw": m.get("kw") or [], "src": m.get("src"),
                "generic": bool(GENERIC.search(line.strip())),
            })
    return out


def collect(D=None):
    """Merge current data.js items into state/agenda.json; return all items (current + history)."""
    D = D or load_datajs()
    hist = read_json(HIST, {})
    t = iso(now())
    for it in items_from(D):
        prev = hist.get(it["item_id"])
        it["first_seen"] = prev["first_seen"] if prev else t
        hist[it["item_id"]] = it
    write_json(HIST, hist)
    return list(hist.values())


def prune(days=60):
    hist = read_json(HIST, {})
    cut = date.fromordinal(today_ny().toordinal() - days).isoformat()
    write_json(HIST, {k: v for k, v in hist.items() if v["meeting_date"] >= cut})


def from_git(since=None):
    """Items from every committed version of data.js (oldest first, newest version of an item wins).
    Lets the backtest see agendas that have since rolled out of data.js."""
    import tempfile
    shas = subprocess.run(["git", "-C", REPO, "log", "--format=%H", "--reverse", "--", "data.js"],
                          check=True, capture_output=True, text=True).stdout.split()
    out = {}
    for sha in shas:
        js = subprocess.run(["git", "-C", REPO, "show", f"{sha}:data.js"], capture_output=True, text=True)
        if js.returncode:
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
            fh.write(js.stdout)
        try:
            for it in items_from(load_datajs(fh.name)):
                if not since or it["meeting_date"] >= since:
                    out[it["item_id"]] = it
        except (subprocess.CalledProcessError, json.JSONDecodeError, KeyError):
            pass
        finally:
            os.unlink(fh.name)
    return list(out.values())
