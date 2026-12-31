#!/usr/bin/env python3
"""Live scores for the World Juniors (WJC 2027) scores box on the home page.

The page cannot read the IIHF's game feed itself (browsers block it), so this script (run every 45 seconds or so during
games by .github/workflows/wjc-live-scores.yml) reads the public schedule/score feed that iihf.com's games page uses and
saves every game's time, teams, status and score to live/wjc_live.json. The workflow pushes that file to the separate
"live-wjc" branch, so frequent updates never rebuild the site. Only written when something changed.
Exit codes: 0 = a game is on or about to start (keep polling), 10 = nothing is happening (stop for now), 1 = feed error.
"""
import datetime, json, os, sys, time, urllib.request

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


def get(path):
    req = urllib.request.Request("https://game-center-api.iihf.com/game-center/tournaments/781/" + path, headers={
        "User-Agent": "Mozilla/5.0 (TopSixHockey scores box; +https://topsixhockey.ca)",
        "Accept": "application/json", "Origin": "https://www.iihf.com", "Referer": "https://www.iihf.com/"})
    return json.load(urllib.request.urlopen(req, timeout=20))


def secs(t):
    try:
        m, s_ = str(t).split(":"); return int(m) * 60 + int(s_)
    except (ValueError, AttributeError):
        return 0


def player_stats(done):
    """Tournament stats for the stat pop-ups, added up from every finished game's IIHF box score (which has +/- for every
    skater and shots, saves and time for every goalie), with the line-ups for jersey numbers and games played.
    {"ps": {team: {number: [GP, G, A, PTS, +/-, PIM]}}, "gs": {team: {number: [GP, GAA, SV%, W, L, OTL, SO]}}}"""
    sk, gk, gk_start = {}, {}, {}
    for n in done:
        lu, bx = get("games/%d/lineups" % n), get("games/%d/box-score" % n)
        ids = {}
        for side in ("home", "guest"):
            team = lu.get(side + "TeamCode")
            for p in lu.get(side) or []:
                num = str(p.get("number") or "0"); ids[str(p.get("playerId"))] = (team, num)
                if p.get("position") == "GK" and p.get("starting"): gk_start[(n, team)] = num
        for b in bx.get("skaters") or []:
            if str(b.get("playerId")) not in ids: continue
            t, m = ids[str(b["playerId"])]
            r = sk.setdefault(t, {}).setdefault(m, [0, 0, 0, 0, 0, 0])
            r[0] += 1; r[1] += int(b.get("goals") or 0); r[2] += int(b.get("assists") or 0)
            r[4] += int(b.get("plusMinus") or 0); r[5] += int(b.get("penaltyMinutes") or 0)
        lost = {lu.get("homeTeamCode"), lu.get("guestTeamCode")}
        for b in bx.get("goalkeepers") or []:
            if b.get("won"): lost.discard(b.get("teamCode"))
        for b in bx.get("goalkeepers") or []:
            sec = secs(b.get("timeOnIce"))
            if str(b.get("playerId")) not in ids or sec <= 0: continue   # dressed, did not play
            t, m = ids[str(b["playerId"])]
            g = gk.setdefault(t, {}).setdefault(m, {"gp": 0, "sec": 0, "sa": 0, "sv": 0, "ga": 0, "w": 0, "l": 0, "so": 0})
            g["gp"] += 1; g["sec"] += sec; g["sa"] += int(b.get("shotsAgainst") or 0); g["sv"] += int(b.get("saves") or 0)
            g["ga"] += int(b.get("goalsAgainst") or 0); g["w"] += 1 if b.get("won") else 0; g["so"] += 1 if b.get("shutout") else 0
            if t in lost and gk_start.get((n, t)) == m: g["l"] += 1   # the loss goes to the starter
    for t in sk:
        for r in sk[t].values(): r[3] = r[1] + r[2]
    gs = {t: {m: [g["gp"], "%.2f" % (g["ga"] * 3600.0 / g["sec"]), ("%.3f" % (g["sv"] / float(g["sa"]))).lstrip("0") if g["sa"] else ".000",
                  g["w"], g["l"], 0, g["so"]] for m, g in v.items()} for t, v in gk.items()}
    return {"ps": sk, "gs": gs}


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
    # tournament stats for the pop-ups: worked out again whenever another game has finished
    done = sorted(x["n"] for x in games if x["st"] not in ("scheduled", "inPlay") and x["n"])
    fresh = old and old.get("at") and time.time() - old["at"] < 1800
    if old and old.get("done") == done and "ps" in old and fresh:
        out.update({"done": done, "ps": old["ps"], "gs": old.get("gs", {}), "at": old["at"]})
    elif done:
        try:
            out.update(player_stats(done)); out["done"] = done; out["at"] = int(time.time())
            # an overtime/shootout loss for the goalie who started that game
            for x in games:
                if x["n"] in done and (x["ot"] or x["so"]):
                    loser = x["g"] if x["hs"] > x["gs"] else x["h"]
                    try:
                        lu = get("games/%d/lineups" % x["n"]); side = "home" if lu.get("homeTeamCode") == loser else "guest"
                        st = next((str(p.get("number")) for p in lu.get(side) or [] if p.get("position") == "GK" and p.get("starting")), None)
                        r = out["gs"].get(loser, {}).get(st)
                        if r and r[4] > 0: r[4] -= 1; r[5] += 1
                    except Exception as e:
                        print("OT loss:", e)
            print("tournament stats updated for games", done)
        except Exception as e:
            print("tournament stats error:", e)
            if old and "ps" in old: out.update({"done": old.get("done", []), "ps": old["ps"], "gs": old.get("gs", {})})
    if old != out:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        json.dump(out, open(OUT, "w"), separators=(",", ":"))
        print("updated:", ", ".join("%s %s-%s %s" % (x["h"], x["hs"], x["gs"], x["g"]) for x in games if x["st"] == "inPlay") or "no game in play")
    return 0 if busy else 10


if __name__ == "__main__":
    sys.exit(main())
