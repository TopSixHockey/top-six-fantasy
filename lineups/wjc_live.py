#!/usr/bin/env python3
"""Live scores for the World Juniors (WJC 2027) scores box on the home page.

The page cannot read the IIHF's game feed itself (browsers block it), so this script (run every 45 seconds or so during
games by .github/workflows/wjc-live-scores.yml) reads the public schedule/score feed that iihf.com's games page uses and
saves every game's time, teams, status and score to live/wjc_live.json. The workflow pushes that file to the separate
"live-wjc" branch, so frequent updates never rebuild the site. Only written when something changed.
Exit codes: 0 = a game is on or about to start (keep polling), 10 = nothing is happening (stop for now), 1 = feed error.
"""
import datetime, json, os, re, sys, time, unicodedata, urllib.request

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


EP_URL = "https://www.eliteprospects.com/league/wjc-20/stats/2026-2027?%spage=%d"
EP_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
         "Accept-Language": "en-US,en;q=0.9"}
EP_TEAM = {"canada": "CAN", "usa": "USA", "united": "USA", "sweden": "SWE", "finland": "FIN", "czechia": "CZE", "czech": "CZE",
           "slovakia": "SVK", "switzerland": "SUI", "germany": "GER", "latvia": "LAT", "norway": "NOR", "denmark": "DEN", "kazakhstan": "KAZ"}


def nrm(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", s)).strip()


def ep_rows(goalies):
    """[(IIHF team code, player name, regularStats)] from Elite Prospects' WJC stats pages (every player, unlike the
    IIHF's leader tables, which only list the top 36 scorers and the goalies with the most minutes)."""
    out, pg = [], 1
    while pg <= 6:
        req = urllib.request.Request(EP_URL % ("tab=goalies&" if goalies else "", pg), headers=EP_UA)
        h = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
        pp = json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S).group(1))["props"]["pageProps"]
        st = ((pp.get("goalieStats") if goalies else pp.get("skaterStats")) or {}).get("stats") or {}
        for e in st.get("edges") or []:
            t = EP_TEAM.get(nrm(e.get("teamName")).split(" ")[0]) if e.get("teamName") else None
            if t and e.get("regularStats") and (e.get("player") or {}).get("name"): out.append((t, e["player"]["name"], e["regularStats"]))
        if not (st.get("pageInfo") or {}).get("hasNextPage"): break
        pg += 1; time.sleep(1.5)
    return out


def ep_fill(sk, gs, names):
    """Fill what the IIHF tables leave out: +/- for every skater and the stat line of every goalie who has played."""
    def find(t, name):
        n = nrm(name)
        if (t, n) in names: return names[(t, n)]
        last = [v for (tt, k), v in names.items() if tt == t and k.split(" ")[-1] == n.split(" ")[-1]]
        return last[0] if len(set(last)) == 1 else None
    def ival(v):
        try: return int(str(v).replace("+", ""))
        except (TypeError, ValueError): return None
    filled = 0
    for t, name, r in ep_rows(False):
        m = find(t, name); row = sk.get(t, {}).get(m) if m else None
        if row and row[4] == "-" and ival(r.get("PM")) is not None: row[4] = ival(r.get("PM")); filled += 1
    time.sleep(1.5)
    for t, name, r in ep_rows(True):
        m = find(t, name); gp = ival(r.get("GP")) or 0
        if not m or gp < 1 or m in gs.get(t, {}): continue
        try: sv = ("%.3f" % float(r.get("SVP"))).lstrip("0")
        except (TypeError, ValueError): sv = ".000"
        try: gaa = "%.2f" % float(r.get("GAA"))
        except (TypeError, ValueError): gaa = "0.00"
        gs.setdefault(t, {})[m] = [gp, gaa, sv, ival(r.get("W")) or 0, ival(r.get("L")) or 0, 0, ival(r.get("SO")) or 0]; filled += 1
    print("Elite Prospects filled %d stat lines" % filled)


def player_stats(done):
    """Tournament stats for the stat pop-ups, from the finished games' line-ups and goal/penalty events, plus the IIHF's
    own scoring (+/-) and goalie tables. {"ps": {team: {number: [GP, G, A, PTS, +/-, PIM]}},
    "gs": {team: {number: [GP, GAA, SV%, W, L, OTL, SO]}}}; +/- is "-" for a player the IIHF table doesn't list."""
    sk, ids, gk_start, names = {}, {}, {}, {}
    for n in done:
        lu, ev = get("games/%d/lineups" % n), get("games/%d/events" % n)
        for side in ("home", "guest"):
            team = lu.get(side + "TeamCode")
            for p in lu.get(side) or []:
                num = str(p.get("number") or "0"); ids[p.get("playerId")] = (team, num)
                names[(team, nrm("%s %s" % (p.get("givenName") or "", p.get("familyName") or "")))] = num
                if p.get("position") == "GK":
                    if p.get("starting"): gk_start[(n, team)] = num
                    continue
                r = sk.setdefault(team, {}).setdefault(num, [0, 0, 0, 0, "-", 0]); r[0] += 1
        for e in ev.get("events") or []:
            if e.get("type") == "goal":
                if e.get("playerId") in ids: t, m = ids[e["playerId"]]; sk.get(t, {}).get(m, [0] * 6)[1] += 1
                for a in e.get("assistIds") or []:
                    if a in ids: t, m = ids[a]; sk.get(t, {}).get(m, [0] * 6)[2] += 1
            elif e.get("type") == "penalty" and e.get("playerId") in ids:
                t, m = ids[e["playerId"]]
                if m in sk.get(t, {}): sk[t][m][5] += int(e.get("penaltyMinutes") or 0)
    for t in sk:
        for r in sk[t].values(): r[3] = r[1] + r[2]
    try:
        for row in get("stats/players/sl").get("rows") or []:
            r = sk.get(row.get("teamCode"), {}).get(str(row.get("number")))
            if r:
                v = str((row.get("values") or {}).get("netResult") or "0").replace("+", "")
                try: r[4] = int(v)
                except ValueError: pass
    except Exception as e:
        print("scoring table:", e)
    gs = {}
    try:
        for row in get("stats/players/gk").get("rows") or []:
            v = row.get("values") or {}; gp = int(row.get("gamesPlayed") or 0); w = int(v.get("gamesWon") or 0); t_ = int(v.get("gamesTied") or 0)
            sv = v.get("svsPerc") or ""
            gs.setdefault(row.get("teamCode"), {})[str(row.get("number"))] = [gp, v.get("goalsAgainstAvg") or "0.00", ("%.3f" % (float(sv) / 100)).lstrip("0") if sv else ".000", w, max(gp - w - t_, 0), 0, int(v.get("shutouts") or 0)]
    except Exception as e:
        print("goalie table:", e)
    try:
        ep_fill(sk, gs, names)
    except Exception as e:
        print("Elite Prospects:", e)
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
