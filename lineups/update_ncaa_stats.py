#!/usr/bin/env python3
"""Nightly NCAA stats refresh (Big Ten, NCHC, Hockey East, CCHA) from NCAA.com box scores.

Adds up every final game's NCAA.com box score (the same public data NCAA.com's game pages show), matches players by
jersey number, and rewrites ONLY the current-season
numbers already on the site:
  - Big Ten:  the `var T = {...}` blocks (per-player "cur") and Michigan State's `var CUR = {...}`
  - NCHC / Hockey East / CCHA:  the last item (stats) of each player row in NCHC_DATA
Skater stats are [GP, G, A, PTS, +/-, PIM]; goalie stats are [GP, GAA, SV%, W, L, OTL, SO].
A player is left alone when the box scores have no line for the number, when the position type doesn't match, or when the
games played is lower than what the site already shows. Goalie W/L/T go to the goalie who played the most minutes.

  python lineups/update_ncaa_stats.py            update index.html
  python lineups/update_ncaa_stats.py --dry      fetch and report, write nothing
  python lineups/update_ncaa_stats.py --probe    fetch only, print how many games and players were found for each team
Exit code 1 when too many teams have no games (feed problem), so the workflow shows a red X.
"""
import datetime, json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(os.path.dirname(HERE), "index.html")
ET = ZoneInfo("America/Toronto")
UA = {"User-Agent": "TopSixHockey-stats (topsixhockey.ca)", "Accept": "application/json"}
H_CONTESTS = "4bcb5e6432fa9da365c0c19af01b1f9015cc7eb5c21e7af2dba308784a166df7"   # NCAA.com scoreboard query (also used by ncaa_live.py)
H_BOX = "a4be206372277e685a002162f3caeecbfd9e61905835735d0ea9e48e336cddd4"        # NCAA.com ice hockey box score query

# Big Ten: site team key -> NCAA.com team name (seoname)
BIGTEN = {"ncaa_michigan": "michigan", "ncaa_michiganstate": "michigan-st", "ncaa_notredame": "notre-dame",
          "ncaa_ohiostate": "ohio-st", "ncaa_wisconsin": "wisconsin", "ncaa_minnesota": "minnesota", "ncaa_pennstate": "penn-st"}
# NCHC_DATA key (NCHC, Hockey East, CCHA) -> NCAA.com team name (seoname)
NCHC = {"duluth": "minn-duluth", "miami": "miami-oh", "denver": "denver", "northdakota": "north-dakota",
        "westernmichigan": "western-mich", "coloradocollege": "colorado-col", "omaha": "neb-omaha", "arizonastate": "arizona-st",
        "stthomas": "st-thomas-mn", "stcloud": "st-cloud-st",
        "bostoncollege": "boston-college", "bostonuniversity": "boston-u", "maine": "maine", "umass": "massachusetts",
        "unh": "new-hampshire", "northeastern": "northeastern", "providence": "providence", "vermont": "vermont",
        "augustana": "augustana-sd", "bemidji": "bemidji-st", "bowlinggreen": "bowling-green", "ferris": "ferris-st",
        "michtech": "michigan-tech", "lakestate": "lake-superior-st", "mnstate": "minn-st-mankato", "nmu": "northern-mich",
        "ecac_quinnipiac": "quinnipiac", "ecac_union": "union-ny", "ecac_dartmouth": "dartmouth", "ecac_clarkson": "clarkson",
        "ecac_rpi": "rensselaer", "ecac_yale": "yale", "ecac_princeton": "princeton", "ecac_harvard": "harvard",
        "ecac_cornell": "cornell", "ecac_stlawrence": "st-lawrence", "ecac_brown": "brown",
        "aha_army": "army", "aha_bentley": "bentley", "aha_niagara": "niagara", "aha_robertmorris": "robert-morris",
        "aha_sacredheart": "sacred-heart", "aha_airforce": "air-force", "aha_holycross": "holy-cross", "aha_canisius": "canisius",
        "ind_alaska": "alas-fairbanks", "ind_liu": "long-island", "ind_lindenwood": "lindenwood"}
OURS = set(BIGTEN.values()) | set(NCHC.values())


def get(url):
    for attempt in (1, 2, 3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2)


def q(meta, h, variables):
    return "https://sdataprod.ncaa.com/?" + urllib.parse.urlencode({
        "meta": meta, "queryName": meta,
        "extensions": json.dumps({"persistedQuery": {"version": 1, "sha256Hash": h}}, separators=(",", ":")),
        "variables": json.dumps(variables, separators=(",", ":"))})


def day_games(day, season):
    d = get(q("GetContests_web", H_CONTESTS, {"sportCode": "MIH", "division": 1, "seasonYear": season,
                                              "contestDate": day.strftime("%m/%d/%Y"), "week": None}))
    out = []
    for c in (d.get("data") or {}).get("contests") or []:
        if c.get("gameState") != "F":
            continue
        t = {x.get("seoname"): x.get("score") for x in c.get("teams") or []}
        if set(t) & OURS:
            out.append((c["contestId"], t))
    return out


def box(cid):
    return get(q("NCAA_GetGamecenterBoxscoreIcehockeyById_web", H_BOX, {"contestId": str(cid), "staticTestEnv": None}))["data"]["boxscore"]


def num(v):
    try:
        return float(v)
    except Exception:
        return 0.0


def season_totals():
    """{team seoname: {jersey number: {"g": is goalie, "st": stat line}}} from every final game involving our teams."""
    now = datetime.datetime.now(ET)
    season = now.year if now.month >= 8 else now.year - 1
    day, days = datetime.date(season, 10, 1), []
    while day <= now.date():
        days.append(day)
        day += datetime.timedelta(days=1)
    with ThreadPoolExecutor(6) as ex:
        sched = list(ex.map(lambda d: day_games(d, season), days))
    games = {cid: t for g in sched for cid, t in g}
    print("%d final games involving our teams since Oct 1" % len(games))
    with ThreadPoolExecutor(6) as ex:
        boxes = list(ex.map(box, list(games)))
    P, G = {}, {}   # P[seo][n] = [GP,G,A,PTS,+/-,PIM];  G[seo][n] = goalie sums
    for cid, bx in zip(games, boxes):
        score = games[cid]
        names = {str(t["teamId"]): t["seoname"] for t in bx["teams"]}
        for tb in bx["teamBoxscore"]:
            seo = names.get(str(tb["teamId"]))
            if seo not in OURS:
                continue
            opp = [v for k, v in score.items() if k != seo]
            mine, theirs = num(score.get(seo)), num(opp[0]) if opp else 0
            res = "W" if mine > theirs else "L" if mine < theirs else "T"
            goalies = [p for p in tb["playerStats"] if p.get("position") == "G" and num(p.get("goalieMinutes")) > 0]
            top = max(goalies, key=lambda p: num(p["goalieMinutes"])) if goalies else None
            for p in tb["playerStats"]:
                n = p.get("number")
                if n is None:
                    continue
                if p.get("position") == "G":
                    if p not in goalies:
                        continue
                    o = G.setdefault(seo, {}).setdefault(n, {"gp": 0, "ga": 0, "sv": 0, "so": 0, "min": 0.0, "W": 0, "L": 0, "T": 0})
                    o["gp"] += 1
                    o["ga"] += int(num(p.get("goalsAllowed")))
                    o["sv"] += int(num(p.get("saves")))
                    o["min"] += num(p.get("goalieMinutes"))
                    if len(goalies) == 1 and theirs == 0:
                        o["so"] += 1
                    if p is top:
                        o[res] += 1
                elif p.get("participated"):
                    o = P.setdefault(seo, {}).setdefault(n, [0, 0, 0, 0, 0, 0])
                    g, a = int(num(p.get("goals"))), int(num(p.get("assists")))
                    o[0] += 1
                    o[1] += g
                    o[2] += a
                    o[3] += g + a
                    o[4] += int(num(p.get("plusminus")))
                    o[5] += int(num(p.get("minutes")))
    out = {}
    for seo, d in P.items():
        for n, st in d.items():
            out.setdefault(seo, {})[n] = {"g": False, "st": st}
    for seo, d in G.items():
        for n, o in d.items():
            gaa = "%.2f" % (o["ga"] * 60.0 / o["min"]) if o["min"] else "-"
            sv = ("%.3f" % (o["sv"] / float(o["sv"] + o["ga"]))).lstrip("0") if o["sv"] + o["ga"] else "-"
            out.setdefault(seo, {})[n] = {"g": True, "st": [o["gp"], gaa, sv, o["W"], o["L"], o["T"], o["so"]]}
    return out


def merge(old, new):
    """The new stat line for a player, or None to leave the player alone."""
    if not new:
        return None
    if old is None:   # a player with no stats line yet
        st = list(new["st"])
        if not new["g"] and st[4] is None:
            st[4] = 0
        return st
    if not isinstance(old, list):
        return None
    if (len(old) == 7) != new["g"] or len(old) != len(new["st"]):
        return None
    if isinstance(old[0], int) and new["st"][0] < old[0]:
        return None
    st = list(new["st"])
    if not new["g"] and st[4] is None:
        st[4] = old[4]
    return st if st != old else None


class Stat:
    def __init__(self):
        self.upd = self.same = self.skip = 0
        self.notes = []


def refresh_cur(obj, ep, S, label):
    """obj: {number: {"cur": [...]}} (Big Ten T block)."""
    for n, o in obj.items():
        if not isinstance(o, dict):
            continue
        new = ep.get(int(n)) if str(n).isdigit() else None
        st = merge(o.get("cur"), new)
        if st is None:
            if new is None:
                S.skip += 1
                S.notes.append("%s #%s: not on EP stats" % (label, n))
            else:
                S.same += 1
            continue
        o["cur"] = st
        S.upd += 1


def js(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def main():
    dry, probe = "--dry" in sys.argv, "--probe" in sys.argv
    src = open(INDEX, encoding="utf-8", newline="").read()   # newline="": keep the file's CRLF line endings untouched
    dec = json.JSONDecoder()
    tot = season_totals()
    EP, bad = {}, []
    allids = [("bt:" + k, v) for k, v in BIGTEN.items()] + [("nc:" + k, v) for k, v in NCHC.items()]
    for tag, seo in allids:
        EP[tag] = tot.get(seo, {})
        if not EP[tag]:
            bad.append(tag)
        print("%-22s %2d players with stats" % (tag, len(EP[tag])))
    if probe:
        sys.exit(0 if len(bad) <= len(allids) * 0.25 else 1)
    if len(bad) > len(allids) * 0.25:
        print("Too many teams with no games (%d of %d) - not touching index.html." % (len(bad), len(allids)))
        sys.exit(1)

    S = Stat()
    edits = []   # (start, end, new text)

    # 1) Big Ten `var T = {...}` blocks (block 1 is keyed by team; the others belong to the `var K = "..."` before them)
    for m in re.finditer(r"var T = ", src):
        a = m.end()
        obj, e = dec.raw_decode(src[a:])
        txt = src[a:a + e]
        if js(obj) != txt:
            print("T block at %d does not round-trip - skipped" % a)
            continue
        if obj and all(k.startswith("ncaa_") for k in obj):
            for k, players in obj.items():
                if "bt:" + k in EP:
                    refresh_cur(players, EP["bt:" + k], S, k)
        else:
            k = re.findall(r'var K = "([^"]+)"', src[:a])[-1]
            if "bt:" + k in EP:
                refresh_cur(obj, EP["bt:" + k], S, k)
        edits.append((a, a + e, js(obj)))

    # 2) Michigan State's CUR dict (`var K = "ncaa_michiganstate"` ... `var CUR = {...}`)
    for m in re.finditer(r"var CUR = ", src):
        a = m.end()
        k = re.findall(r'var K = "([^"]+)"', src[:a])[-1]
        obj, e = dec.raw_decode(src[a:])
        ep = EP.get("bt:" + k)
        if ep is None:
            continue
        for n, st0 in list(obj.items()):
            new = ep.get(int(n)) if n.isdigit() else None
            st = merge(st0, new)
            if st is None:
                S.same += 1 if new else 0
                S.skip += 0 if new else 1
                continue
            obj[n] = st
            S.upd += 1
        edits.append((a, a + e, json.dumps(obj, ensure_ascii=False)))

    # 3) NCHC_DATA (NCHC, Hockey East, CCHA)
    a = src.index("NCHC_DATA = ") + len("NCHC_DATA = ")
    data, e = dec.raw_decode(src[a:])
    if js(data) != src[a:a + e]:
        print("NCHC_DATA does not round-trip - not touching it")
    else:
        for k, t in data.items():
            ep = EP.get("nc:" + k)
            if ep is None:
                continue
            for r in t["p"]:
                new = ep.get(r[0])
                if new is not None and (r[1] == "G") != new["g"]:
                    new = None
                st = merge(r[9] if len(r) > 9 else None, new)
                if st is None:
                    if new is None:
                        S.skip += 1
                        S.notes.append("%s #%s: not on EP stats" % (k, r[0]))
                    else:
                        S.same += 1
                    continue
                if len(r) > 9:
                    r[9] = st
                else:
                    r.append(st)
                S.upd += 1
        edits.append((a, a + e, js(data)))

    print("\nupdated %d players, %d already current, %d left alone (no EP stats line)" % (S.upd, S.same, S.skip))
    if S.upd == 0:
        print("No changes.")
        return
    out, pos = [], 0
    for a, b, t in sorted(edits):
        out.append(src[pos:a])
        out.append(t)
        pos = b
    out.append(src[pos:])
    new_src = "".join(out)
    if dry:
        print("dry run: nothing written")
        return
    with open(INDEX, "w", encoding="utf-8", newline="") as f:
        f.write(new_src)
    print("index.html updated")


if __name__ == "__main__":
    main()
