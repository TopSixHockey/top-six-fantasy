#!/usr/bin/env python3
"""Alumni in the NHL: current NHL players who played for an OHL / WHL / QMJHL / USHL / NCAA team on the site.

1. Lists every NHL team (standings) and its current roster from the NHL's own site (api-web.nhle.com).
2. For each player not already in lineups/nhl_alumni_cache.json, reads his career (player "landing" page): regular-season
   rows with at least one game in the OHL, WHL, QMJHL, USHL or NCAA. Junior and college history does not change, so each
   player is read once; failed look-ups are retried on the next run. Rosters are read fresh every run (trades, call-ups).
3. Matches those team names to the site's teams (names read from index.html in headless Chrome, like ncaa_alumni.py)
   and writes var NHL_ALUM = {"t": {abbr: NHL team name}, "a": {site key: [[name, abbr, seasons, number, pos, NHL id], ...]},
   "p": {NHL id: [birth date, height, weight, birthplace, NHL draft, NHL seasons (this one and the four before it)]}}
   into index.html. The page builds each team's "Alumni in the NHL" list from it (not PWHL or World Juniors teams).

Usage: python lineups/nhl_alumni.py [--dry]
"""
import concurrent.futures, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ncaa_alumni as na   # page dump (headless Chrome), JSON fetch and season text helpers

ROOT = na.ROOT
INDEX = na.INDEX
CACHE = os.path.join(ROOT, "lineups", "nhl_alumni_cache.json")
API = "https://api-web.nhle.com/v1"
LEAGUES = ("OHL", "WHL", "QMJHL", "USHL", "NCAA")
# The NHL's player pages label many college seasons by conference instead of "NCAA" (Dylan Larkin's Michigan year is "Big Ten"): all of these are NCAA
COLLEGE_LEAGUES = ("ECAC", "ECAC Hockey", "H-East", "Hockey East", "NCHC", "CCHA", "Big Ten", "WCHA", "AHA", "A-Hockey", "Atlantic Hockey")
CAREER_V = 2          # bump to read every player's career again (v2: conference-labelled college seasons count)
PRE = {"OHL": "", "WHL": "whl_", "QMJHL": "qmjhl_", "USHL": "ushl_", "NCAA": "ncaa_"}
NTDP = ["ushl_usntdp17", "ushl_usntdp18"]
# Former names of teams that are on the site (same franchise, renamed or moved). Keys that are not on the site are ignored.
EXTRA = {
    # Shane's rules: Hamilton = Brantford, Mississauga Steelheads = Brampton; not Plymouth (Flint), Belleville (Brantford),
    # St. Michael's Majors (Brampton) or the Brampton Battalion (North Bay)
    "OHL": {"mississauga steelheads": "brampton", "hamilton bulldogs": "hamilton", "hamilton": "hamilton"},
    # Winnipeg Ice = Wenatchee (not Kootenay); PEI Rocket = Charlottetown; not Chilliwack Bruins (Victoria)
    "WHL": {"winnipeg": "whl_wenatchee", "winnipeg ice": "whl_wenatchee"},
    "QMJHL": {"cape breton screaming eagles": "qmjhl_capbreton", "p e i rocket": "qmjhl_charlottetown", "pei rocket": "qmjhl_charlottetown", "p e i": "qmjhl_charlottetown", "pei": "qmjhl_charlottetown",
              "saint jean sea dogs": "qmjhl_saintjohn"},
    "USHL": {}, "NCAA": {},
}
# Old teams that share a city with a site team but are not counted as that team (never matched by city)
NOT_SAME = {"OHL": {"brampton battalion", "mississauga st michael s majors", "st michael s majors", "st michael s", "toronto st michael s majors",
                    "plymouth whalers", "belleville bulls", "mississauga icedogs"},
            "WHL": {"kootenay ice", "kootenay", "chilliwack bruins", "chilliwack"},
            "QMJHL": {"montreal junior", "montreal juniors", "junior de montreal", "st john s fog devils"}}
# NHL spellings of schools that do not reduce to the site name by the rules in school()
NCAA_ALIAS = {
    "rensselaer polytechnic institute": "rpi", "rensselaer polytechnic inst": "rpi", "rensselaer": "rpi",
    "massachusetts": "umass", "massachusetts amherst": "umass", "massachusetts lowell": "umasslowell", "mass lowell": "umasslowell",
    "nebraska omaha": "omaha", "omaha": "omaha", "alaska fairbanks": "alaska", "alaska anchorage": "alaskaanchorage",
    "rochester institute of technology": "rit", "rochester inst of tech": "rit", "rochester institute of tech": "rit",
    "american international": "aic", "american international college": "aic", "long island": "liu",
    "us military academy": "army", "united states military academy": "army", "army west point": "army",
    "us air force academy": "airforce", "united states air force academy": "airforce", "air force academy": "airforce",
    "connecticut": "uconn", "new hampshire": "unh", "miami": "miamioh", "miami of ohio": "miamioh",
    "minnesota duluth": "minnesotaduluth", "miami university ohio": "miamioh", "umass amherst": "umass",
    "minnesota state university mankato": "minnesotastate", "minnesota state mankato": "minnesotastate", "st cloud state": "stcloudstate", "st lawrence": "stlawrence",
    "miami u": "miamioh", "u minn duluth": "minnesotaduluth", "brown u": "brown",
    "michigan technological": "michigantech", "lake superior state": "lakesuperiorstate", "bowling green state": "bowlinggreen",
}


def nrm(s):
    return na.nrm(str(s or "").replace("œ", "oe").replace("Œ", "Oe"))


def sq(s):
    return re.sub(r"[^a-z]", "", nrm(s))


def season_txt(s):
    s = str(s)
    return "%s-%s" % (s[:4], s[6:8]) if len(s) == 8 else s


def school(name):
    """'Univ. of Wisconsin' -> 'wisconsin', 'Michigan State Univ.' -> 'michigan state'; 'Boston University' / 'Boston College' stay."""
    t = re.sub(r"\buniv\b", "university", nrm(name))
    t = re.sub(r"^(the )?(u|univ|university|college) of ", "", t)   # the NHL also writes "U. of Michigan"
    if t not in ("boston university", "boston college", "colorado college"):
        t = re.sub(r" (university|college)$", "", t)
    return t


def ncaa_keys(team, names):
    core = school(team)
    ks = [k for k in names if k.startswith("ncaa_")]
    al = NCAA_ALIAS.get(core)
    if al and "ncaa_" + al in names:
        return ["ncaa_" + al]
    c = re.sub(r"[^a-z]", "", core)
    hit = [k for k in ks if k[5:] == c]
    if hit:
        return hit[:1]
    hit = [k for k in ks if sq(names[k]).startswith(c)]
    if len(hit) > 1:   # "Michigan" also starts "Michigan State Spartans": keep the shortest site name
        hit.sort(key=lambda k: len(names[k]))
        if len(sq(names[hit[0]])) == len(sq(names[hit[1]])):
            return []
    return hit[:1]


def team_keys(lg, team, names, alias, season=""):
    t = nrm(team)
    yr = int(season[:4]) if season[:4].isdigit() else 0
    if lg == "USHL" and re.search(r"ntdp|national|team usa|usa hockey", t):
        return [k for k in NTDP if k in names]
    if lg == "NCAA":
        return ncaa_keys(team, names)
    if t in NOT_SAME.get(lg, ()): return []
    pre = PRE[lg]
    def in_lg(k): return k.startswith(pre) if pre else not k.startswith(("whl_", "qmjhl_", "ushl_", "ncaa_", "wjc_", "pwhl_"))
    ks = [k for k, v in names.items() if in_lg(k) and nrm(v) == t]
    if not ks and t in alias and in_lg(alias[t]): ks = [alias[t]]
    if not ks and lg == "OHL" and t in ("brampton", "mississauga") and yr:
        # City only: "Brampton" before 2024-25 is the Battalion (left out); "Mississauga" from 2012-13 is the Steelheads
        # (now Brampton); before that the St. Michael's Majors and the IceDogs (both left out)
        if t == "brampton": ks = ["brampton"] if yr >= 2024 else []
        else: ks = ["brampton"] if yr >= 2012 else []
        if not ks: return []
    if not ks and t in EXTRA.get(lg, {}) and EXTRA[lg][t] in names: ks = [EXTRA[lg][t]]
    if not ks:
        # The NHL often gives only the city ("London", "Cape Breton Screaming Eagles" -> "Cape Breton"):
        # drop words from the end until exactly one site team in this league starts with what is left
        w = t.split()
        while w and not ks:
            pre_t = " ".join(w)
            if len(pre_t) >= 4:
                hit = [k for k, v in names.items() if in_lg(k) and (nrm(v) + " ").startswith(pre_t + " ")]
                if len(hit) == 1: ks = hit
                elif len(hit) > 1: break
            w = w[:-1]
    return ks[:1]


def career(pid):
    d = na.get_json("%s/player/%s/landing" % (API, pid))
    rows = []
    for r in d.get("seasonTotals") or []:
        lg = r.get("leagueAbbrev")
        if lg in COLLEGE_LEAGUES: lg = "NCAA"
        if lg in LEAGUES and r.get("gameTypeId") == 2 and int(r.get("gamesPlayed") or 0) > 0:
            rows.append([lg, (r.get("teamName") or {}).get("default", ""), season_txt(r.get("season")), int(r.get("gamesPlayed") or 0)])
    return rows


# Pop-up details for the "Alumni in the NHL" cards
PROV = {"Ontario": "ON", "Quebec": "QC", "Québec": "QC", "British Columbia": "BC", "Alberta": "AB", "Manitoba": "MB", "Saskatchewan": "SK",
        "Nova Scotia": "NS", "New Brunswick": "NB", "Newfoundland and Labrador": "NL", "Newfoundland": "NL", "Prince Edward Island": "PE",
        "Yukon": "YT", "Northwest Territories": "NT", "Nunavut": "NU",
        "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
        "District of Columbia": "DC", "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA",
        "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN",
        "Mississippi": "MS", "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ",
        "New Mexico": "NM", "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR",
        "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX", "Utah": "UT",
        "Vermont": "VT", "Virginia": "VA", "Washington": "WA", "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY"}
OLD_TEAMS = {"ARI": "Arizona Coyotes", "PHX": "Phoenix Coyotes", "ATL": "Atlanta Thrashers"}


def season_start():
    t = time.gmtime()
    return t.tm_year if t.tm_mon >= 9 else t.tm_year - 1


def profile(pid, teams):
    """Pop-up details: birth date, size, birthplace, NHL draft, and NHL regular seasons (this one and the four before it)."""
    d = na.get_json("%s/player/%s/landing" % (API, pid))
    hi = int(d.get("heightInInches") or 0)
    ht = "%d'%d\"" % (hi // 12, hi % 12) if hi else ""
    city = (d.get("birthCity") or {}).get("default", "")
    prov = (d.get("birthStateProvince") or {}).get("default", "")
    ctry = d.get("birthCountry") or ""
    tail = PROV.get(prov, prov) if ctry in ("CAN", "USA") and prov else ctry
    home = ", ".join(x for x in (city, tail) if x)
    dd = d.get("draftDetails") or {}
    if dd.get("year"):
        ab = dd.get("teamAbbrev") or ""
        draft = "%d · Round %d, #%d · %s" % (dd["year"], int(dd.get("round") or 0), int(dd.get("overallPick") or 0), teams.get(ab) or OLD_TEAMS.get(ab) or ab)
    else:
        draft = "Undrafted"
    s0 = season_start()
    first = (s0 - 4) * 10000 + (s0 - 3)
    g = d.get("position") == "G"
    rows = []
    for r in d.get("seasonTotals") or []:
        if r.get("leagueAbbrev") != "NHL" or r.get("gameTypeId") != 2 or int(r.get("season") or 0) < first:
            continue
        tm = (r.get("teamName") or {}).get("default", "")
        gp = int(r.get("gamesPlayed") or 0)
        if g:
            gaa, sv = r.get("goalsAgainstAvg"), r.get("savePctg")
            rows.append([season_txt(r.get("season")), tm, gp, "%.2f" % gaa if gaa is not None else "-",
                         ("%.3f" % sv).lstrip("0") if sv is not None else "-", int(r.get("wins") or 0), int(r.get("losses") or 0),
                         int(r.get("otLosses") or 0), int(r.get("shutouts") or 0)])
        else:
            rows.append([season_txt(r.get("season")), tm, gp, int(r.get("goals") or 0), int(r.get("assists") or 0), int(r.get("points") or 0),
                         int(r.get("plusMinus") or 0), int(r.get("pim") or 0)])
    rows.reverse()   # newest season first
    return [d.get("birthDate") or "", ht, int(d.get("weightInPounds") or 0), home, draft, rows]


LOGO_DIR = os.path.join(ROOT, "jerseys", "nhl", "logos")


def logos(abbrs):
    """NHL team logos for the past-seasons table (jerseys/nhl/logos/<abbr>.svg), downloaded once from the NHL's site."""
    import urllib.request
    os.makedirs(LOGO_DIR, exist_ok=True)
    have = []
    for ab in abbrs:
        path = os.path.join(LOGO_DIR, ab + ".svg")
        if not os.path.exists(path):
            for var in ("dark", "light"):   # the dark-background version suits the coloured pop-ups
                try:
                    req = urllib.request.Request("https://assets.nhle.com/logos/nhl/svg/%s_%s.svg" % (ab, var), headers={"User-Agent": "Mozilla/5.0"})
                    b = urllib.request.urlopen(req, timeout=20).read()
                    if b"<svg" in b[:2000]:
                        open(path, "wb").write(b)
                        print("  logo saved: %s (%s)" % (ab, var))
                        break
                except Exception as e:
                    print("  logo %s_%s failed: %s" % (ab, var, str(e)[:80]))
        if os.path.exists(path):
            have.append(ab)
    return have


def main(dry=False):
    na.JS_DUMP = """
() => {
  const names = {};
  for (const k of Object.keys(C)) if (!/^(wjc_|pwhl_)/.test(k)) names[k] = C[k][0];
  return {names, alias: (typeof TLA !== 'undefined') ? TLA : {}};
}
"""
    d = na.dump_page()
    names, alias = d["names"], {nrm(a): k for a, k in (d.get("alias") or {}).items()}
    print("Site teams (not PWHL / World Juniors): %d" % len(names))

    st = na.get_json(API + "/standings/now").get("standings") or []
    teams = {}
    for s in st:
        ab = (s.get("teamAbbrev") or {}).get("default")
        if ab: teams[ab] = (s.get("teamName") or {}).get("default") or ab
    if len(teams) < 30:
        raise SystemExit("only %d NHL teams in the standings; stopping so the lists are not emptied" % len(teams))
    roster = []
    for ab in sorted(teams):
        r = na.get_json("%s/roster/%s/current" % (API, ab))
        for grp in ("forwards", "defensemen", "goalies"):
            for p in r.get(grp) or []:
                nm = "%s %s" % ((p.get("firstName") or {}).get("default", ""), (p.get("lastName") or {}).get("default", ""))
                roster.append({"id": p["id"], "name": nm.strip(), "ab": ab, "num": p.get("sweaterNumber"),
                               "pos": "G" if grp == "goalies" else "D" if grp == "defensemen" else "F"})
    print("NHL teams: %d; players on current rosters: %d" % (len(teams), len(roster)))
    if len(roster) < 600:
        raise SystemExit("only %d NHL players found; stopping so the lists are not emptied" % len(roster))

    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    todo = [p for p in roster if not (cache.get(str(p["id"])) or {}).get("ok") or (cache.get(str(p["id"])) or {}).get("v") != CAREER_V]
    print("Careers to read: %d" % len(todo))

    def work(p):
        try: return str(p["id"]), {"ok": True, "t": career(p["id"]), "at": int(time.time()), "v": CAREER_V, "p": (cache.get(str(p["id"])) or {}).get("p")}
        except Exception as e: return str(p["id"]), {"ok": False, "err": str(e)[:200], "at": int(time.time())}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for i, (pid, res) in enumerate(ex.map(work, todo), 1):
            if res.get("ok") or not (cache.get(pid) or {}).get("ok"): cache[pid] = res   # a failed re-read keeps the last good copy
            if i % 100 == 0: print("  read %d / %d" % (i, len(todo)))
    bad = sum(1 for p in roster if not (cache.get(str(p["id"])) or {}).get("ok"))
    if bad: print("Career look-ups that failed (retried next run): %d" % bad)

    out, unknown = {}, {}
    for p in roster:
        per = {}
        for lg, team, season, gp in (cache.get(str(p["id"])) or {}).get("t", []):
            ks = team_keys(lg, team, names, alias, season)
            if not ks:
                unknown["%s|%s" % (lg, team)] = unknown.get("%s|%s" % (lg, team), 0) + 1
                continue
            for k in ks: per.setdefault(k, []).append(season)
        for k, ss in per.items():
            out.setdefault(k, []).append([p["name"], p["ab"], na.seasons_txt(ss), p["num"], p["pos"], p["id"]])
    for k in out:
        out[k].sort(key=lambda r: (teams.get(r[1], r[1]), r[0].split(" ")[-1], r[0]))
    if unknown:
        print("Team names not matched to a site team (ignored), most players first:")
        for t, n in sorted(unknown.items(), key=lambda x: (x[0].split("|")[0], -x[1]))[:150]:
            print("   %3d  %s" % (n, t))
    tot = sum(len(v) for v in out.values())
    print("Site teams with NHL alumni: %d; player-team rows: %d" % (len(out), tot))
    print("Most NHL alumni: " + ", ".join("%s %d" % (k, len(v)) for k, v in sorted(out.items(), key=lambda x: -len(x[1]))[:15]))
    for k in ("london", "whl_portland", "qmjhl_halifax", "ushl_usntdp18", "ncaa_bostonuniversity", "ncaa_michigan"):
        if k in out: print("  %s: %s" % (k, "; ".join("%s (%s, %s)" % (r[0], r[1], r[2]) for r in out[k][:8])))
    # Pop-up details, read fresh every run (this season's stats change daily); a failed read keeps the last good copy
    ids = sorted({r[5] for v in out.values() for r in v})
    def pwork(pid):
        try: return pid, profile(pid, teams)
        except Exception: return pid, None
    got = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for pid, pr in ex.map(pwork, ids):
            if pr is not None:
                cache.setdefault(str(pid), {})["p"] = pr
                got += 1
    profs = {str(pid): cache[str(pid)]["p"] for pid in ids if (cache.get(str(pid)) or {}).get("p")}
    print("Pop-up details read: %d of %d players (%d kept from an earlier run)" % (got, len(ids), len(profs) - got))
    if profs:
        k0 = sorted(profs)[0]
        print("  e.g. %s: %s" % (k0, json.dumps(profs[k0], ensure_ascii=False)[:300]))
    if dry: return
    json.dump(cache, open(CACHE, "w"), indent=0, ensure_ascii=False, sort_keys=True)
    data = {"t": teams, "a": out, "p": profs, "l": logos(sorted(set(teams) | {"ARI"}))}
    raw = open(INDEX, "rb").read().decode("utf-8")
    i = raw.find("var NHL_ALUM = ")
    if i < 0: print("index.html has no var NHL_ALUM placeholder"); return
    j = i + len("var NHL_ALUM = ")
    _, end = json.JSONDecoder().raw_decode(raw[j:])
    new = raw[:j] + json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + raw[j + end:]
    if new != raw:
        open(INDEX, "wb").write(new.encode("utf-8"))
        print("index.html updated")
    else:
        print("No change")


if __name__ == "__main__":
    main("--dry" in sys.argv)
