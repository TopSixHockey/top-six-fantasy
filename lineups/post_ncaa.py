#!/usr/bin/env python3
"""Posts NCAA - Big Ten lineups to X the same way the CHL ones go out (three screenshots of the team's page).

NCAA lineups are entered by hand in index.html (from each team's own X lineup post), so there is no queue:
this script runs whenever index.html is pushed (see .github/workflows/post-ncaa-x.yml), reads every ncaa_* team
from the page, and posts any team whose "Last game" line is new since the last run. What was already posted is
remembered in lineups/ncaa_x_posted.json, so a team is never posted twice for the same game.

Reuses the CHL poster (post_to_x.py) for the screenshots, the X API calls and the retry/limit handling.
Posts only when the repository variable X_POSTING is "true" and the four X secrets exist; otherwise it just logs.

  python lineups/post_ncaa.py                 normal run (post every team with a new game line)
  python lineups/post_ncaa.py --test KEY      post ONE real test card ("TEST (please ignore)") for e.g. ncaa_michigan
  python lineups/post_ncaa.py --force KEY     post that team's current lineup now, even if it was posted before
  python lineups/post_ncaa.py --check-times   only print the puck-drop time found for each team (posts nothing)

Every post must show the local puck-drop time: a team whose time cannot be found yet is held back and tried
again on the next run (the workflow also runs every 15 minutes in the afternoon and evening for this).
"""
import datetime, hashlib, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_to_x as X

STATE = os.path.join(X.ROOT, "lineups", "ncaa_x_posted.json")
# X post id of each lineup posted (lineup id -> {"tweet", "sig", "backup"}), so a backup account's lineup can be replaced
TWEETS = os.path.join(X.ROOT, "lineups", "ncaa_x_tweets.json")
BACKUP_MARK = "not the team's own account"   # the watcher writes this in the note of lines read from a backup account
# NCHC teams (their posts get #NCHC instead of #BigTen).
NCHC_KEYS = {"ncaa_minnesotaduluth", "ncaa_miamioh", "ncaa_denver", "ncaa_northdakota", "ncaa_westernmichigan",
             "ncaa_coloradocollege", "ncaa_omaha", "ncaa_arizonastate", "ncaa_stthomas", "ncaa_stcloudstate"}
# CCHA teams (their posts get #CCHA). Not posted until the CCHA pages are made public: this script reads the public page.
CCHA_KEYS = {"ncaa_augustana", "ncaa_bemidjistate", "ncaa_bowlinggreen", "ncaa_ferrisstate", "ncaa_michigantech",
             "ncaa_lakesuperiorstate", "ncaa_minnesotastate", "ncaa_northernmichigan"}
# Hockey East teams (their posts get #HockeyEast). Public since Dec 5, 2026.
HE_KEYS = {"ncaa_bostoncollege", "ncaa_bostonuniversity", "ncaa_maine", "ncaa_umass", "ncaa_unh", "ncaa_northeastern",
           "ncaa_providence", "ncaa_vermont"}
# ECAC teams (their posts get #ECAC). Public since Dec 5, 2026.
ECAC_KEYS = {"ncaa_quinnipiac", "ncaa_union", "ncaa_dartmouth", "ncaa_clarkson", "ncaa_rpi", "ncaa_yale", "ncaa_princeton", "ncaa_harvard", "ncaa_cornell", "ncaa_stlawrence", "ncaa_brown"}
# Atlantic Hockey teams (their posts get #AtlanticHockey). Public since Dec 6, 2026.
AHA_KEYS = {"ncaa_army", "ncaa_bentley", "ncaa_niagara", "ncaa_robertmorris", "ncaa_sacredheart", "ncaa_airforce", "ncaa_holycross", "ncaa_canisius"}
# Independent teams. Public on the website since Dec 8, 2026, but NOT posted to X (owner decision: the division is too small).
IND_KEYS = {"ncaa_alaska", "ncaa_liu", "ncaa_lindenwood"}
# Team hashtags for the posts (after #NCAAHockey and #BigTen or #NCHC). Edit here to change them.
TAGS = {
    "ncaa_michigan": "GoBlue",
    "ncaa_michiganstate": "GoGreen",
    "ncaa_minnesota": "SkiUMah",
    "ncaa_notredame": "GoIrish",
    "ncaa_ohiostate": "GoBucks",
    "ncaa_pennstate": "WeAre",
    "ncaa_wisconsin": "OnWisconsin",
}
MONTHS = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
READ = """() => Object.keys(L).filter(k => k.indexOf('ncaa_') === 0 || k.indexOf('ushl_') === 0 || k.indexOf('pwhl_') === 0).map(k => ({
  key: k, name: (C[k] || [k])[0], game: L[k].game || '', note: L[k].note || '',
  F: L[k].F || [], D: L[k].D || [], G: L[k].G || []}))"""


def caption(item):
    d = datetime.date.fromisoformat(item["date_only"])
    when_line = "%s %d, %d" % (d.strftime("%b"), d.day, d.year)
    if item.get("local"):
        when, ab = X.local_when(item)
        when_line = "%s %s · %s %d, %d" % (when.strftime("%I:%M %p").lstrip("0"), ab, when.strftime("%b"), when.day, when.year)
    tags = ["#NCAAHockey"] + ([] if item["key"] in IND_KEYS else ["#HockeyEast" if item["key"] in HE_KEYS else ("#NCHC" if item["key"] in NCHC_KEYS else ("#CCHA" if item["key"] in CCHA_KEYS else ("#ECAC" if item["key"] in ECAC_KEYS else ("#AtlanticHockey" if item["key"] in AHA_KEYS else "#BigTen"))))]) + (["#" + TAGS[item["key"]]] if TAGS.get(item["key"]) else [])
    if item["key"].startswith("ushl_"): tags = ["#USHL"]   # USHL posts: just #USHL
    if item["key"].startswith("pwhl_"): tags = ["#PWHL"]   # PWHL posts: just #PWHL
    return "\U0001F3D2 %s lines %s %s\n%s\n\n%s" % (item["team"], item["vsat"], item["opp"], when_line, " ".join(tags))


X.caption = caption   # post_item() builds its text with this
X.reply_league = lambda item: "PWHL" if item["key"].startswith("pwhl_") else ("USHL" if item["key"].startswith("ushl_") else "NCAA")   # follow-up reply: "<Team> lines and the rest of tonight's NCAA lineups --> topsixhockey.ca"


ESPN_ID = {
    "ncaa_michigan": 130, "ncaa_michiganstate": 127, "ncaa_notredame": 87, "ncaa_ohiostate": 194,
    "ncaa_wisconsin": 275, "ncaa_minnesota": 135, "ncaa_pennstate": 213, "ncaa_minnesotaduluth": 134,
    "ncaa_miamioh": 193, "ncaa_denver": 2172, "ncaa_northdakota": 155, "ncaa_westernmichigan": 2711,
    "ncaa_coloradocollege": 2144, "ncaa_omaha": 2437, "ncaa_arizonastate": 9, "ncaa_stthomas": 2900,
    "ncaa_stcloudstate": 2594,
    "ncaa_bostoncollege": 103, "ncaa_bostonuniversity": 104, "ncaa_maine": 311, "ncaa_umass": 113, "ncaa_unh": 160,
    "ncaa_northeastern": 111, "ncaa_providence": 2507, "ncaa_vermont": 261,
    "ncaa_quinnipiac": 2514, "ncaa_union": 2785, "ncaa_dartmouth": 159, "ncaa_clarkson": 2137, "ncaa_rpi": 2528, "ncaa_yale": 43, "ncaa_princeton": 163, "ncaa_harvard": 108, "ncaa_cornell": 172, "ncaa_stlawrence": 2779, "ncaa_brown": 225,
    "ncaa_army": 349, "ncaa_bentley": 2060, "ncaa_niagara": 315, "ncaa_robertmorris": 2523, "ncaa_sacredheart": 2529,
    "ncaa_airforce": 2005, "ncaa_holycross": 107, "ncaa_canisius": 2099,
    "ncaa_alaska": 298, "ncaa_liu": 110133, "ncaa_lindenwood": 2815,
}
# Time zone of each team's own rink (home games). Away and neutral games use the rink's state or province.
HOME_ZONE = {
    "ncaa_michigan": "ET", "ncaa_michiganstate": "ET", "ncaa_notredame": "ET", "ncaa_ohiostate": "ET",
    "ncaa_pennstate": "ET", "ncaa_miamioh": "ET", "ncaa_westernmichigan": "ET",
    "ncaa_wisconsin": "CT", "ncaa_minnesota": "CT", "ncaa_minnesotaduluth": "CT", "ncaa_northdakota": "CT",
    "ncaa_omaha": "CT", "ncaa_stthomas": "CT", "ncaa_stcloudstate": "CT",
    "ncaa_coloradocollege": "MT", "ncaa_denver": "MT", "ncaa_arizonastate": "MST",
    "ncaa_bostoncollege": "ET", "ncaa_bostonuniversity": "ET", "ncaa_maine": "ET", "ncaa_umass": "ET", "ncaa_unh": "ET",
    "ncaa_northeastern": "ET", "ncaa_providence": "ET", "ncaa_vermont": "ET",
    "ncaa_quinnipiac": "ET", "ncaa_union": "ET", "ncaa_dartmouth": "ET", "ncaa_clarkson": "ET", "ncaa_rpi": "ET", "ncaa_yale": "ET", "ncaa_princeton": "ET", "ncaa_harvard": "ET", "ncaa_cornell": "ET", "ncaa_stlawrence": "ET", "ncaa_brown": "ET",
    "ncaa_augustana": "CT", "ncaa_bemidjistate": "CT", "ncaa_minnesotastate": "CT", "ncaa_bowlinggreen": "ET", "ncaa_ferrisstate": "ET",
    "ncaa_michigantech": "ET", "ncaa_lakesuperiorstate": "ET", "ncaa_northernmichigan": "ET",
    "ncaa_army": "ET", "ncaa_bentley": "ET", "ncaa_niagara": "ET", "ncaa_robertmorris": "ET", "ncaa_sacredheart": "ET",
    "ncaa_airforce": "MT", "ncaa_holycross": "ET", "ncaa_canisius": "ET",
    "ncaa_alaska": "AKT", "ncaa_liu": "ET", "ncaa_lindenwood": "CT",
}
STATE_ZONE = {}
for _z, _s in {
    "ET": "ME NH VT MA RI CT NY NJ PA DE MD DC VA WV OH MI NC SC GA FL IN KY ON QC NS NB PE NL",
    "CT": "IL WI MN IA MO ND SD NE KS OK TX AR LA MS AL TN MB SK",
    "MT": "CO UT WY MT NM ID AB",
    "PT": "CA WA OR NV BC",
    "MST": "AZ",
    "AKT": "AK",
}.items():
    for _x in _s.split():
        STATE_ZONE[_x] = _z
ZONE_TZ = {"ET": "America/New_York", "CT": "America/Chicago", "MT": "America/Denver", "MST": "America/Phoenix",
           "PT": "America/Los_Angeles", "AKT": "America/Anchorage"}
# post_to_x.local_when() reads these names; the labels below are what shows in the post.
ZONE_KEY = {"ET": "America/New_York", "CT": "America/Chicago", "MT": "America/Edmonton", "PT": "America/Los_Angeles",
            "MST": "America/Phoenix", "AKT": "America/Anchorage"}
X.ZONE_LABEL.setdefault("America/Phoenix", "MST")
X.ZONE_LABEL.setdefault("America/Anchorage", "AKT")


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


NCAA_HASH = "4bcb5e6432fa9da365c0c19af01b1f9015cc7eb5c21e7af2dba308784a166df7"   # NCAA.com scoreboard query (same one ncaa_live.py uses)
# Rinks outside Eastern time for teams the site does not cover (home team of an away game). Everything else is Eastern.
OTHER_ZONE = {"airforce": "MT", "alaska": "AKT", "alaskaanchorage": "AKT", "alaskafairbanks": "AKT", "lindenwood": "CT",
              "alasanchorage": "AKT", "alasfairbanks": "AKT"}
NAME_KEY = {}   # team name on the site -> team key (filled in by main)
SEO = {}        # team key -> the team's NCAA.com id, e.g. "lake-superior-state" (filled in by main from the page's NCSEO)
LIVE_FEED = "https://raw.githubusercontent.com/TopSixHockey/top-six-fantasy/live/ncaa_live.json"   # the site's own NCAA scoreboard


def _variants(name):
    """The name with and without its last one or two words, so "Augustana Vikings" also matches NCAA.com's "Augustana (SD)"
    and "RPI Engineers" matches "RPI"."""
    w = (name or "").split()
    out = {v for v in (_norm(" ".join(w[:k])) for k in range(max(1, len(w) - 2), len(w) + 1)) if len(v) >= 3}
    return out | {NAME_ALIAS[v] for v in out if v in NAME_ALIAS}


# Short names the site uses -> the name NCAA.com uses
NAME_ALIAS = {"rpi": "rensselaer", "umass": "massachusetts", "unh": "newhampshire", "uconn": "connecticut", "uml": "umasslowell",
              "und": "northdakota", "umd": "minnesotaduluth", "bu": "bostonu", "bc": "bostoncollege", "liu": "longisland"}


def ncaa_time(item):
    """Backup for espn_time(): (puck drop in the rink's time zone, zone label) from NCAA.com's scoreboard, or None."""
    day = datetime.date.fromisoformat(item["date_only"])
    q = "https://sdataprod.ncaa.com/?" + urllib.parse.urlencode({
        "meta": "GetContests_web",
        "extensions": json.dumps({"persistedQuery": {"version": 1, "sha256Hash": NCAA_HASH}}, separators=(",", ":")),
        "queryName": "GetContests_web",
        "variables": json.dumps({"sportCode": "MIH", "division": 1, "seasonYear": day.year if day.month >= 8 else day.year - 1,
                                 "contestDate": day.strftime("%m/%d/%Y"), "week": None}, separators=(",", ":"))})
    contests = None
    for _try in range(3):
        try:
            req = urllib.request.Request(q, headers={"User-Agent": "TopSixHockey-lineup-bot (topsixhockey.ca)", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                contests = (json.loads(r.read()).get("data") or {}).get("contests") or []
            break
        except Exception as e:
            print("NCAA.com scoreboard lookup failed:", str(e)[:80])
            X.time.sleep(3)
    if not contests:
        if contests is not None: print("NCAA.com scoreboard had no games for", item["date_only"])
        return None
    me, opp = _variants(item["team"]), _variants(item["opp"])

    def names(t):
        return [n for n in (_norm(t.get(k)) for k in ("nameShort", "nameFull", "seoname")) if len(n) >= 3]

    def score(t, wants):   # length of the longest name of t that matches one of wants (0 = no match)
        return max([len(n) for n in names(t) for w in wants if n in w or w in n] or [0])

    best = None
    for c in contests:
        ts = c.get("teams") or []
        if len(ts) != 2 or not str(c.get("startTimeEpoch") or "").isdigit():
            continue
        a, b = ts
        s = max(min(score(a, me), score(b, opp)), min(score(b, me), score(a, opp)))
        if s and (best is None or s > best[0]):
            best = (s, c)
    if not best:
        return None
    c = best[1]
    utc = datetime.datetime.fromtimestamp(int(c["startTimeEpoch"]), datetime.timezone.utc)
    home = next((t for t in c["teams"] if t.get("isHome")), None)
    lab = None
    if home is not None:
        if score(home, me) and not score(home, opp):
            lab = HOME_ZONE.get(item["key"])
        else:
            hits = sorted(((score(home, _variants(nm)), k) for nm, k in NAME_KEY.items() if k != item["key"]), reverse=True)
            if hits and hits[0][0]:
                lab = HOME_ZONE.get(hits[0][1])
            if not lab:
                hn = names(home)
                lab = next((z for n, z in OTHER_ZONE.items() if any(n == x or n in x for x in hn)), None)
    lab = lab or "ET"
    return utc.astimezone(ZoneInfo(ZONE_TZ[lab])), lab


def site_time(item):
    """Last backup, with no name matching at all: the site's own NCAA scoreboard feed (live/ncaa_live.json), searched by
    the team's NCAA.com id. A team plays once a day, so a misspelled or wrong opponent on the game line does not matter."""
    seo = SEO.get(item["key"])
    if not seo:
        return None
    games = None
    for _try in range(2):
        try:
            req = urllib.request.Request(LIVE_FEED + "?t=%d" % int(X.time.time()), headers={"User-Agent": "TopSixHockey-lineup-bot"})
            with urllib.request.urlopen(req, timeout=30) as r:
                games = json.load(r).get("games") or []
            break
        except Exception as e:
            print("site scoreboard lookup failed:", str(e)[:80])
            X.time.sleep(3)
    if not games:
        return None
    hits = [g for g in games if g.get("date") == item["date_only"] and str(g.get("start") or "").isdigit()
            and any(t.get("seo") == seo for t in g.get("teams") or [])]
    if len(hits) != 1:
        return None
    g = hits[0]
    utc = datetime.datetime.fromtimestamp(int(g["start"]), datetime.timezone.utc)
    home = next((t for t in g["teams"] if t.get("home")), None)
    lab = None
    if home:
        hk = next((k for k, s in SEO.items() if s == home.get("seo")), None)
        lab = HOME_ZONE.get(hk) if hk else (OTHER_ZONE.get(_norm(home.get("seo"))) or OTHER_ZONE.get(_norm(home.get("name"))))
    lab = lab or "ET"
    print(item["team"], "-> time taken from the site's own scoreboard")
    return utc.astimezone(ZoneInfo(ZONE_TZ[lab])), lab


def game_time(item):
    """Puck drop from ESPN, then NCAA.com, then the site's own scoreboard feed (needs no opponent name)."""
    got = None
    for fn, label in ((espn_time, "ESPN"), (ncaa_time, "NCAA.com"), (site_time, "site scoreboard")):
        try:
            got = fn(item)
        except Exception as e:
            print(label, "time lookup error:", str(e)[:80])
        if got:
            break
    return got


def espn_time(item):
    """(puck drop in the rink's own time zone, zone label) from ESPN's team schedule, or None if unknown."""
    tid = ESPN_ID.get(item["key"])
    if not tid:
        return None
    day = datetime.date.fromisoformat(item["date_only"])
    url = "https://site.api.espn.com/apis/site/v2/sports/hockey/mens-college-hockey/teams/%d/schedule?season=%d" % (
        tid, day.year + 1 if day.month >= 7 else day.year)
    events = None
    for _try in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "TopSixHockey-lineup-bot"})
            with urllib.request.urlopen(req, timeout=30) as r:
                events = json.load(r).get("events", [])
            break
        except Exception as e:
            print("schedule lookup failed:", str(e)[:80])
            X.time.sleep(3)
    if events is None:
        return None
    cands = []
    for e in events:
        try:
            utc = datetime.datetime.fromisoformat(e["date"].replace("Z", "+00:00"))
        except Exception:
            continue
        if utc.astimezone(X.ET).date() == day and e.get("timeValid") is not False:
            cands.append((e, utc))
    want = _norm(item["opp"])

    def opp_ok(e):
        for c in e["competitions"][0].get("competitors", []):
            t = c.get("team", {})
            if str(t.get("id")) == str(tid):
                continue
            for k in ("displayName", "location", "shortDisplayName", "nickname"):
                n = _norm(t.get(k))
                if n and want and (n in want or want in n):
                    return True
        return False

    pick = [c for c in cands if opp_ok(c[0])] or (cands if len(cands) == 1 else [])
    if not pick:
        return None
    e, utc = pick[0]
    comp = e["competitions"][0]
    home = [c for c in comp.get("competitors", []) if c.get("homeAway") == "home"]
    lab = None
    if home and str(home[0].get("team", {}).get("id")) == str(tid) and not comp.get("neutralSite"):
        lab = HOME_ZONE.get(item["key"])
    if not lab:
        lab = STATE_ZONE.get(((comp.get("venue") or {}).get("address") or {}).get("state"))
    lab = lab or "ET"
    return utc.astimezone(ZoneInfo(ZONE_TZ[lab])), lab


def _ushl_norm(s):
    s = _norm(s)
    return "usahockeyntdp" if "ntdp" in s else s


def ushl_time(item):
    """(puck drop in the arena's own time zone, zone label) from the USHL's HockeyTech scorebar, or None if unknown."""
    day = datetime.date.fromisoformat(item["date_only"])
    back = max(1, min(30, (datetime.datetime.now(X.ET).date() - day).days + 1))
    url = ("https://lscluster.hockeytech.com/feed/index.php?feed=modulekit&view=scorebar&numberofdaysahead=1"
           "&numberofdaysback=%d&key=e828f89b243dc43f&client_code=ushl&lang=en&fmt=json" % back)
    games = None
    for _try in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "TopSixHockey-lineup-bot"})
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)
            games = (d.get("SiteKit") or d).get("Scorebar") or []
            break
        except Exception as e:
            print("USHL schedule lookup failed:", str(e)[:80])
            X.time.sleep(3)
    if games is None:
        return None
    me, opp = _ushl_norm(item["team"]), _ushl_norm(item["opp"])
    same = lambda x, y: bool(x) and bool(y) and (x in y or y in x)   # e.g. "Force" -> "Fargo Force"
    mine = []   # (game, opponent matches) for each of this team's games that day
    for g in games:
        if g.get("Date") != item["date_only"]:
            continue
        h, v = _ushl_norm(g.get("HomeLongName")), _ushl_norm(g.get("VisitorLongName"))
        if same(me, h) or same(me, v):
            mine.append((g, (same(me, h) and same(opp, v)) or (same(me, v) and same(opp, h))))
    # the opponent's name may be misspelled on the site: one game for the team that day is enough
    pick = [g for g, ok in mine if ok] or ([mine[0][0]] if len(mine) == 1 else [])
    for g in pick[:1]:
        try:
            utc = datetime.datetime.fromisoformat(g["GameDateISO8601"]).astimezone(datetime.timezone.utc)
        except Exception:
            return None
        lab = "CT" if "Chicago" in (g.get("Timezone") or "") else "ET"
        return utc.astimezone(ZoneInfo(ZONE_TZ[lab])), lab
    return None


# PWHL home arenas outside Eastern time (by the start of the home team's name); everything else is Eastern
PWHL_ZONE = {"minnesota": "CT", "sanjose": "PT", "seattle": "PT", "vancouver": "PT", "vegas": "PT"}


def pwhl_time(item):
    """(puck drop in the home arena's time zone, zone label) from the PWHL's HockeyTech scorebar, or None if unknown."""
    day = datetime.date.fromisoformat(item["date_only"])
    back = max(1, min(30, (datetime.datetime.now(X.ET).date() - day).days + 1))
    url = ("https://lscluster.hockeytech.com/feed/index.php?feed=modulekit&view=scorebar&numberofdaysahead=1"
           "&numberofdaysback=%d&key=446521baf8c38984&client_code=pwhl&lang=en&fmt=json" % back)
    games = None
    for _try in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "TopSixHockey-lineup-bot"})
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)
            games = (d.get("SiteKit") or d).get("Scorebar") or []
            break
        except Exception as e:
            print("PWHL schedule lookup failed:", str(e)[:80])
            X.time.sleep(3)
    if games is None:
        return None
    me = _norm(item["team"])
    for g in games:
        if g.get("Date") != item["date_only"]:
            continue
        h, v = _norm(g.get("HomeLongName")), _norm(g.get("VisitorLongName"))
        if me not in (h, v):
            continue
        try:
            utc = datetime.datetime.fromisoformat(g["GameDateISO8601"]).astimezone(datetime.timezone.utc)
        except Exception:
            return None
        lab = next((z for c, z in PWHL_ZONE.items() if h.startswith(c)), "ET")
        return utc.astimezone(ZoneInfo(ZONE_TZ[lab])), lab
    return None


def add_time(it):
    """Adds the real puck-drop time (local to the rink) so the post says e.g. 7:30 PM CT. No time found -> nothing added."""
    got = ushl_time(it) if it["key"].startswith("ushl_") else (pwhl_time(it) if it["key"].startswith("pwhl_") else None)
    if not got and not it["key"].startswith("pwhl_"):
        got = game_time(it)   # NCAA teams, and USHL teams playing an NCAA team (e.g. the NTDP)
    if not got:
        print(it["team"], "-> game time not found")
        return
    when, lab = got
    it["start"] = when.astimezone(datetime.timezone.utc).isoformat()
    it["zone"] = ZONE_KEY[lab]
    it["local"] = when.replace(tzinfo=None).isoformat()


def game_id(key, vsat, opp, day):
    # keyed on team + opponent + date, so changing the label text ("Today:" / "Last game:") never causes a repost
    return "ncaa:%s:%s" % (key, hashlib.sha1(("%s|%s|%s" % (vsat, opp, day)).encode("utf-8")).hexdigest()[:8])


def item_from(row):
    m = re.search(r"<b>(vs|at) (.*?)</b>\s*·\s*([A-Z][a-z]{2}) (\d{1,2}), (\d{4})", row["game"])
    if not m or not (row["F"] and row["D"] and row["G"]): return None
    day = datetime.date(int(m.group(5)), MONTHS[m.group(3)], int(m.group(4)))
    return {"id": game_id(row["key"], m.group(1), m.group(2), day.isoformat()), "lg": "pwhl" if row["key"].startswith("pwhl_") else ("ushl" if row["key"].startswith("ushl_") else "ncaa"), "key": row["key"], "team": row["name"],
            "opp": m.group(2), "vsat": m.group(1), "date_only": day.isoformat(),
            "start": datetime.datetime.combine(day, datetime.time(19, 0), tzinfo=X.ET).isoformat(),
            "entry": {"F": row["F"], "D": row["D"], "G": row["G"]}, "note": row.get("note") or "",
            "sig": hashlib.sha1(json.dumps([row["F"], row["D"], row["G"]], sort_keys=True).encode("utf-8")).hexdigest()[:12]}


def delete_post(tid, creds):
    """Deletes one of our own X posts. True when it is gone."""
    url = X.API + "/tweets/" + str(tid)
    req = urllib.request.Request(url, method="DELETE", headers={"Authorization": X.oauth1_header("DELETE", url, *creds),
                                                                "User-Agent": "TopSixHockey-lineup-bot"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status in (200, 204)
    except urllib.error.HTTPError as e:
        print("delete of post", tid, "failed:", e.code, e.read()[:200])
        return e.code == 404
    except Exception as e:
        print("delete of post", tid, "failed:", e)
        return False


def fix_backups(items, state, tweets, colors, caps, creds, shooter):
    """A lineup first posted from a team's backup account (e.g. Maine's @TilRaftersRing) and later corrected by the team's
    own account: delete the old X post and post the team's own lineup. If the two match, nothing is posted again."""
    today = datetime.datetime.now(X.ET).date().isoformat()
    for it in items:
        rec = tweets.get(it["id"])
        if not rec or not rec.get("backup") or it["id"] not in state or BACKUP_MARK in it["note"]:
            continue
        if it["date_only"] < today:        # a past game's lines corrected later: leave the old X post alone
            continue
        if rec.get("sig") == it["sig"]:
            rec["backup"] = False          # the team's own lines match what was posted
            continue
        add_time(it)
        if not it.get("zone"):
            continue                       # no puck-drop time yet: try again next run
        if it.get("start") and datetime.datetime.fromisoformat(it["start"]) + datetime.timedelta(minutes=LATE_POST_MIN) <= datetime.datetime.now(datetime.timezone.utc):   # owner rule: lines may be posted up to 20 minutes after puck drop, never later
            print(it["team"], "-> more than %d minutes after puck drop; not posting it" % LATE_POST_MIN)
            continue
        if not delete_post(rec["tweet"], creds):
            continue
        out, info = X.post_item(it, colors, caps.get(it["key"]), creds, shooter=shooter)
        print(it["team"], "-> replaced the backup account's post with the team's own lineup:", out, info)
        if out == "ok":
            tweets[it["id"]] = {"tweet": str(info), "sig": it["sig"], "backup": False}
        else:                              # old post is gone: let the normal run post it again
            tweets.pop(it["id"], None)
            state.remove(it["id"])
        X.time.sleep(X.PAUSE_S)


# PWHL lineups are posted to X only for games from this day on (owner decision, Dec 12, 2026: nothing for the games already played that day)
LATE_POST_MIN = 20   # lines may be posted up to this many minutes after puck drop (owner decision, Dec 31, 2026)
PWHL_X_START = "2026-12-13"
# USHL lineups are posted to X only for the two US NTDP teams (owner decision, Dec 16, 2026); every other USHL team is website only
USHL_X_KEYS = {"ushl_usntdp17", "ushl_usntdp18"}


def main(argv):
    posting = os.environ.get("X_POSTING", "").lower() == "true"
    creds = X.creds_from_env()
    src = open(X.INDEX, encoding="utf-8").read()
    colors, caps = X.load_colors(src), X.load_caps(src)
    blk = re.search(r"NCSEO = \{(.*?)\}", src, re.S)    # team key -> NCAA.com id, for site_time()
    if blk:
        SEO.update(re.findall(r'(ncaa_\w+):\s*"([^"]+)"', blk.group(1)))
    SEO.update(re.findall(r'NCSEO\.(ncaa_\w+)\s*=\s*"([^"]+)"', src))
    import shots
    shooter = shots.Shooter().__enter__()
    try:
        items = [i for i in (item_from(r) for r in shooter.page.evaluate(READ)) if i and i["key"] not in IND_KEYS and not (i["key"].startswith("ushl_") and i["key"] not in USHL_X_KEYS) and not (i["key"].startswith("pwhl_") and i["date_only"] < PWHL_X_START)]   # Independent: website only, no X posts (owner decision, Dec 8, 2026)
        # Hockey East is public (Dec 5, 2026): its lineups are posted like the other conferences.
        # ECAC is public (Dec 5, 2026): its lineups are posted like the other conferences.
        by_key = {i["key"]: i for i in items}
        NAME_KEY.update({i["team"]: i["key"] for i in items})
        state = X.load(STATE, None)
        tweets = X.load(TWEETS, {})
        mode = argv[0] if argv else ""

        if mode == "--check-times":            # just report the puck-drop time found for each of today's teams
            today = datetime.datetime.now(X.ET).date().isoformat()
            for it in [i for i in items if i["date_only"] == today]:
                add_time(it)
                print("%-34s %s %s -> %s" % (it["team"], it["vsat"], it["opp"], ("%s %s" % (it["local"], it["zone"])) if it.get("zone") else "NOT FOUND"))
            return 0

        if mode in ("--test", "--force"):
            it = by_key.get(argv[1])
            if not it: print("no NCAA lineup for", argv[1]); return 1
            if not creds: print("The four X secrets are not all set."); return 1
            add_time(it)
            out, info = X.post_item(it, colors, caps.get(it["key"]), creds, prefix="TEST (please ignore) – " if mode == "--test" else "", shooter=shooter)
            print(it["team"], "->", out, info)
            if mode == "--force" and out in ("ok", "dup"):
                state = state or []
                if it["id"] not in state: state.append(it["id"])
                X.save(STATE, state[-500:])
            return 0 if out in ("ok", "dup") else 1

        if state is None:                      # first ever run: remember what is there, post nothing
            X.save(STATE, [i["id"] for i in items]); print("baseline saved for", len(items), "teams"); return 0

        if posting and creds:
            fix_backups(items, state, tweets, colors, caps, creds, shooter)
            X.save(TWEETS, dict(list(tweets.items())[-300:]))
            X.save(STATE, state[-500:])
        todo = [i for i in items if i["id"] not in state]
        if not todo: print("Nothing new to post"); return 0
        if not posting or not creds:
            print("X posting is OFF (needs X_POSTING=true and the four X secrets). Would have posted:", ", ".join(i["team"] for i in todo))
            return 0
        today = datetime.datetime.now(X.ET).date().isoformat()
        for it in todo:
            if it["date_only"] < today:      # never post a game from an earlier day (e.g. lines corrected the next morning)
                print(it["team"], "-> the game day is over; not posting it")
                state.append(it["id"])
                continue
            add_time(it)
            if not it.get("zone"):           # every post must show the local puck-drop time: hold it and try again next run
                print(it["team"], "-> held back until its puck-drop time can be found (next run)")
                continue
            if it.get("start") and datetime.datetime.fromisoformat(it["start"]) + datetime.timedelta(minutes=LATE_POST_MIN) <= datetime.datetime.now(datetime.timezone.utc):   # owner rule (Dec 19, 2026, changed Dec 31): lines may still be posted up to 20 minutes after puck drop, never later
                print(it["team"], "-> more than %d minutes after puck drop; not posting it" % LATE_POST_MIN)
                state.append(it["id"])
                continue
            out, info = X.post_item(it, colors, caps.get(it["key"]), creds, shooter=shooter)
            print(it["team"], "->", out, info)
            if out in ("ok", "dup"): state.append(it["id"])
            if out == "ok": tweets[it["id"]] = {"tweet": str(info), "sig": it["sig"], "backup": BACKUP_MARK in it["note"]}
            elif out in ("limit", "fatal"): break          # try again on the next run
            X.time.sleep(X.PAUSE_S)
        X.save(STATE, state[-500:])
        X.save(TWEETS, dict(list(tweets.items())[-300:]))
        return 0
    finally:
        try: shooter.__exit__(None, None, None)
        except Exception: pass


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
