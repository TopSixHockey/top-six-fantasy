#!/usr/bin/env python3
"""Top Six Fantasy: keep the PWHL player pool (the players table) in step with the league's team rosters.

The CHL pool was loaded once by hand; the PWHL pool is refreshed from the league feed before every stats update,
so signings, trades and call-ups appear on their own. Players are only ever added or updated, never deleted
(a player on a fantasy team must stay in the pool).

Usage:
    python stats/sync_pwhl_players.py          # upsert every PWHL roster player into players
    python stats/sync_pwhl_players.py --dry    # fetch and report, write nothing

Needs only the Python standard library. Reuses the feed and Supabase helpers in update_stats.py.
Environment: SUPABASE_URL, SUPABASE_SERVICE_KEY (same secrets as the stats update).
"""
import json
import os
import sys
import urllib.error
import urllib.request

import update_stats as U

LEAGUE = "PWHL"


def walk_people(o, out):
    if isinstance(o, list):
        for x in o:
            walk_people(x, out)
    elif isinstance(o, dict):
        if "tp_jersey_number" in o and o.get("player_id"):
            out.append(o)
        else:
            for v in o.values():
                walk_people(v, out)


def pos_group(pos):
    pos = str(pos or "").upper()
    if pos == "G":
        return "G"
    if pos in ("D", "LD", "RD"):
        return "D"
    return "F"


def roster_rows():
    sid = U.pick_season(LEAGUE)
    data = U.ht(LEAGUE, feed="modulekit", view="teamsbyseason", season_id=sid)
    teams = data["SiteKit"]["Teamsbyseason"]
    out = {}
    for t in teams:
        people = []
        try:
            walk_people(U.ht(LEAGUE, feed="modulekit", view="roster", season_id=sid, team_id=t["id"])["SiteKit"]["Roster"], people)
        except Exception as e:
            print("  roster failed for %s: %s" % (t.get("name"), e))
            continue
        for p in people:
            if str(p.get("active", "1")) == "0" or str(p.get("hidden", "0")) == "1":
                continue
            num = str(p.get("tp_jersey_number") or "").strip()
            name = (str(p.get("first_name") or "").strip() + " " + str(p.get("last_name") or "").strip()).strip()
            if not name:
                continue
            pos = str(p.get("position") or "").upper()
            row = {
                "id": "pwhl-%s" % p["player_id"],
                "league": LEAGUE,
                "team": str(t.get("name") or "").strip(),
                "num": int(num) if num.isdigit() else None,
                "name": name,
                "pos": {"LD": "D", "RD": "D"}.get(pos, pos or "F"),   # pos_group is worked out by the database from pos
                "dob": p.get("birthdate") or p.get("rawbirthdate") or None,
                "is_import": False,
                "nhl_drafted": False,
            }
            out[row["id"]] = row
        print("  %s: %d players" % (t.get("name"), len([p for p in people])))
    return list(out.values())


def upsert(rows):
    base = os.environ["SUPABASE_URL"].rstrip("/")
    for i in range(0, len(rows), 300):
        batch = rows[i:i + 300]
        req = urllib.request.Request(
            base + "/rest/v1/players?on_conflict=id",
            data=json.dumps(batch).encode(),
            headers=U.sb_headers({"Prefer": "resolution=merge-duplicates,return=minimal"}),
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                r.read()
        except urllib.error.HTTPError as e:
            print("ERROR writing players: HTTP %s %s" % (e.code, e.reason))
            print("  database said:", e.read().decode("utf-8", "replace")[:800])
            sys.exit(1)


def main(dry):
    rows = roster_rows()
    by = {}
    for r in rows:
        g = pos_group(r["pos"])
        by[g] = by.get(g, 0) + 1
    print("PWHL roster players: %d (F %d, D %d, G %d)" % (len(rows), by.get("F", 0), by.get("D", 0), by.get("G", 0)))
    if len(rows) < 150 or by.get("G", 0) < 12:
        print("ERROR: the rosters look incomplete; nothing written")
        sys.exit(1)
    if dry:
        print("dry run: nothing written; first row:", json.dumps(rows[0]))
        return
    upsert(rows)
    print("done: upserted %d PWHL players" % len(rows))


if __name__ == "__main__":
    main("--dry" in sys.argv)
