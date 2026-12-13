#!/usr/bin/env python3
"""Nightly PWHL snapshot: player stats and team rosters.

The PWHL pop-ups used to read the HockeyTech stats feed live in every visitor's browser, so the numbers moved all day.
This job reads the same feeds once a night (skaters, goalies, and each team's roster) and writes lineups/pwhl_stats.json;
the page reads that file instead (and only falls back to the live feed if the file can't be loaded).

  python lineups/update_pwhl_stats.py          write lineups/pwhl_stats.json
  python lineups/update_pwhl_stats.py --dry    fetch and report, write nothing
"""
import json, os, re, sys, time, urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pwhl_stats.json")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
KEY = "446521baf8c38984"
SEASON = "11"   # 2026-27 regular season, same id index.html uses (pwhlLoad)
BASE = "https://lscluster.hockeytech.com/feed/index.php?"
KEEP = ["player_id", "name", "jersey_number", "team_code", "games_played", "goals", "assists", "points", "plus_minus", "penalty_minutes",
        "goals_against_average", "save_percentage", "wins", "losses", "ot_losses", "shutouts"]


def get(q, tries=3):
    last = None
    for _ in range(tries):
        try:
            req = urllib.request.Request(BASE + q + "&key=%s&client_code=pwhl&lang=en&fmt=json" % KEY, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                t = r.read().decode("utf-8", "replace").strip()
            if t.startswith("("):
                t = t[1:-1]
            return json.loads(t)
        except Exception as e:
            last = e
            time.sleep(3)
    raise last


def stats(pos):
    d = get("feed=statviewfeed&view=players&season=%s&team=all&position=%s&rookie=0&statsType=standard&rookieOnly=0&league_id=1&limit=3000&sort=%s&division=-1&conference=-1"
            % (SEASON, pos, "points" if pos == "skaters" else "wins"))
    out = {}

    def walk(o):
        if isinstance(o, list):
            for x in o:
                walk(x)
        elif isinstance(o, dict):
            r = o.get("row")
            if isinstance(r, dict) and r.get("player_id") is not None and r.get("games_played") is not None and not isinstance(r["games_played"], (dict, list)):
                x = {k: r[k] for k in KEEP if k in r}
                x["_g"] = pos == "goalies"
                out[str(r["player_id"])] = x
            else:
                for v in o.values():
                    walk(v)
    walk(d)
    return out


def rosters():
    sk = get("feed=modulekit&view=seasons")["SiteKit"]
    sid = next(x["season_id"] for x in sk["Seasons"] if str(x.get("career")) == "1" and str(x.get("playoff")) == "0" and "pre" not in str(x.get("season_name", "")).lower())
    teams = get("feed=modulekit&view=teamsbyseason&season_id=%s" % sid)["SiteKit"]["Teamsbyseason"]
    out = {}
    for t in teams:
        people = []

        def walk(o):
            if isinstance(o, list):
                for x in o:
                    walk(x)
            elif isinstance(o, dict):
                if "tp_jersey_number" in o:
                    if str(o.get("tp_jersey_number", "")).isdigit():
                        people.append([int(o["tp_jersey_number"]), o.get("first_name", ""), o.get("last_name", ""), o.get("position", "")])
                else:
                    for v in o.values():
                        walk(v)
        try:
            walk(get("feed=modulekit&view=roster&season_id=%s&team_id=%s" % (sid, t["id"]))["SiteKit"]["Roster"])
        except Exception as e:
            print("roster failed for", t.get("name"), str(e)[:80])
            continue
        out[re.sub(r"[^a-z]", "", str(t.get("name", "")).lower())] = {"name": t.get("name"), "players": sorted(people)}
    return out


def main():
    dry = "--dry" in sys.argv
    sk, go, ros = stats("skaters"), stats("goalies"), rosters()
    print("PWHL skaters: %d, goalies: %d, teams with rosters: %d" % (len(sk), len(go), len(ros)))
    if len(sk) < 80 or len(go) < 10 or len(ros) < 8:
        print("Feed looks incomplete - keeping the previous snapshot.")
        sys.exit(1)
    snap = {"asof": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "rows": dict(sk, **go), "rosters": ros}
    text = json.dumps(snap, ensure_ascii=False, separators=(",", ":"))
    try:
        old = json.load(open(OUT, encoding="utf-8"))
        same = old["rows"] == snap["rows"] and old.get("rosters") == snap["rosters"]
    except Exception:
        same = False
    if same:
        print("No changes in the PWHL numbers.")
        return
    if dry:
        print("dry run: would write %d bytes" % len(text))
        return
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
