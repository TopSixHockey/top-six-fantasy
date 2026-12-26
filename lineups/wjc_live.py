#!/usr/bin/env python3
"""Live scores for the World Juniors (WJC 2027) scores box on the home page.

The page cannot read the IIHF's game feed itself (browsers block it), so this script (run every 45 seconds or so during
games by .github/workflows/wjc-live-scores.yml) reads the public schedule/score feed that iihf.com's games page uses and
saves every game's time, teams, status and score to live/wjc_live.json. The workflow pushes that file to the separate
"live-wjc" branch, so frequent updates never rebuild the site. Only written when something changed.
Exit codes: 0 = a game is on or about to start (keep polling), 10 = nothing is happening (stop for now), 1 = feed error.
"""
import datetime, json, os, sys, urllib.request

FEED = "https://game-center-api.iihf.com/game-center/tournaments/781/schedule"
# TSN's scoreboard feed (same data as tsn.ca/world-juniors/scores) has the game clock, which the IIHF feed does not
TSN = "https://next-gen.sports.bellmedia.ca/v2/schedule/sports/hockey/leagues/iihf_juniors?brand=tsn&grouping=%s&lang=en&nbDaysOrWeeksToShow=1"
TSN_CODE = {"SWI": "SUI", "DEU": "GER", "LVA": "LAT", "SLO": "SVK", "CZR": "CZE"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "live", "wjc_live.json")
SOON = 75     # minutes before a puck drop when polling starts (the hourly start always lands inside it)


def tsn_clocks(days):
    """{frozenset of two team codes: "1st 12:34"} for games TSN shows as in progress; {} if TSN can't be read."""
    out = {}
    for day in days:
        try:
            req = urllib.request.Request(TSN % day, headers={"User-Agent": "Mozilla/5.0 (TopSixHockey scores box; +https://topsixhockey.ca)",
                                                            "Accept": "application/json", "Origin": "https://www.tsn.ca", "Referer": "https://www.tsn.ca/"})
            d = json.load(urllib.request.urlopen(req, timeout=15))
        except Exception as e:
            print("TSN feed error:", e); continue
        for g in d.get(day) or []:
            ev = g.get("event") or {}
            if ev.get("statusId") not in (2, 3): continue   # 2 = in progress, 3 = intermission ("End 1st")
            a, b = [TSN_CODE.get((ev.get(s) or {}).get("shortName") or "", (ev.get(s) or {}).get("shortName") or "") for s in ("top", "bottom")]
            if a and b and ev.get("formattedTime"): out[frozenset((a, b))] = str(ev["formattedTime"]).strip()
    return out


def main():
    req = urllib.request.Request(FEED, headers={
        "User-Agent": "Mozilla/5.0 (TopSixHockey scores box; +https://topsixhockey.ca)",
        "Accept": "application/json", "Origin": "https://www.iihf.com", "Referer": "https://www.iihf.com/"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=20))
    except Exception as e:
        print("IIHF feed error:", e); return 1
    games, busy = [], False
    now = datetime.datetime.now(datetime.timezone.utc)
    for g in d.get("games") or []:
        st = g.get("status") or ""
        games.append({"n": g.get("number"), "d": g.get("dateTime"), "h": g.get("homeTeamCode"), "g": g.get("guestTeamCode"),
                      "st": st, "tx": g.get("statusText") or "", "hs": g.get("homeScore") or 0, "gs": g.get("guestScore") or 0,
                      "ot": bool(g.get("overtime")), "so": bool(g.get("shootout")), "stage": g.get("stage") or ""})
        if st == "inPlay": busy = True
        try:
            t = datetime.datetime.fromisoformat(g["dateTime"])
            if st == "scheduled" and t - datetime.timedelta(minutes=SOON) <= now <= t + datetime.timedelta(minutes=30): busy = True
        except Exception:
            pass
    if not games:
        print("IIHF feed had no games"); return 1
    if busy and any(x["st"] == "inPlay" for x in games):
        et = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5)))
        clk = tsn_clocks(sorted({et.date().isoformat(), (et - datetime.timedelta(hours=6)).date().isoformat()}))
        for x in games:
            if x["st"] == "inPlay" and frozenset((x["h"], x["g"])) in clk: x["clk"] = clk[frozenset((x["h"], x["g"]))]
    out = {"games": games}
    old = None
    try: old = json.load(open(OUT))
    except Exception: pass
    if old != out:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        json.dump(out, open(OUT, "w"), separators=(",", ":"))
        print("updated:", ", ".join("%s %s-%s %s" % (x["h"], x["hs"], x["gs"], x["g"]) for x in games if x["st"] == "inPlay") or "no game in play")
    return 0 if busy else 10


if __name__ == "__main__":
    sys.exit(main())
