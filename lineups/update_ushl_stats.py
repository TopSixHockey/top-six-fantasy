#!/usr/bin/env python3
"""Nightly USHL stats snapshot.

The USHL pop-ups used to read the HockeyTech stats feed live in every visitor's browser, so the numbers moved all
day. This job reads the same two feeds (skaters and goalies) once a night and writes lineups/ushl_stats.json; the
page reads that file instead (and only falls back to the live feed if the file can't be loaded).

  python lineups/update_ushl_stats.py          write lineups/ushl_stats.json
  python lineups/update_ushl_stats.py --dry    fetch and report, write nothing
"""
import json, os, re, sys, urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "ushl_stats.json")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
SEASON = "91"   # same season id index.html uses (ushlLoadStats)
KEEP = ["name", "jersey_number", "games_played", "goals", "assists", "points", "plus_minus", "penalty_minutes",
        "goals_against_average", "save_percentage", "wins", "losses", "ot_losses", "shutouts", "team_code"]


def url(pos):
    return ("https://lscluster.hockeytech.com/feed/index.php?feed=statviewfeed&view=players&season=%s&team=all&position=%s"
            "&rookie=0&statsType=standard&rookieOnly=0&league_id=1&limit=3000&sort=%s&division=-1&conference=-1"
            "&key=e828f89b243dc43f&client_code=ushl&lang=en&fmt=json") % (SEASON, pos, "points" if pos == "skaters" else "wins")


def fetch(pos):
    req = urllib.request.Request(url(pos), headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        t = r.read().decode("utf-8", "replace").strip()
    if t.startswith("("):
        t = t[1:-1]
    return json.loads(t)


def rows_of(d, goalie):
    out = []

    def walk(o):
        if isinstance(o, list):
            for x in o:
                walk(x)
        elif isinstance(o, dict):
            r = o.get("row")
            if isinstance(r, dict) and r.get("games_played") is not None and not isinstance(r["games_played"], (dict, list)):
                x = {k: r[k] for k in KEEP if k in r}
                x["_g"] = goalie
                out.append(x)
            else:
                for v in o.values():
                    walk(v)
    walk(d)
    return out


def main():
    dry = "--dry" in sys.argv
    sk = rows_of(fetch("skaters"), False)
    go = rows_of(fetch("goalies"), True)
    print("USHL skaters: %d, goalies: %d" % (len(sk), len(go)))
    if len(sk) < 300 or len(go) < 20:
        print("Feed looks incomplete - keeping the previous snapshot.")
        sys.exit(1)
    snap = {"asof": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "rows": sk + go}
    text = json.dumps(snap, ensure_ascii=False, separators=(",", ":"))
    old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
    try:
        same = json.loads(old)["rows"] == snap["rows"]
    except Exception:
        same = False
    if same:
        print("No changes in the USHL numbers.")
        return
    if dry:
        print("dry run: would write %d bytes" % len(text))
        return
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
