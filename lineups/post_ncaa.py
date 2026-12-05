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
"""
import datetime, hashlib, json, os, re, sys, urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_to_x as X

STATE = os.path.join(X.ROOT, "lineups", "ncaa_x_posted.json")
# NCHC teams (their posts get #NCHC instead of #BigTen).
NCHC_KEYS = {"ncaa_minnesotaduluth", "ncaa_miamioh", "ncaa_denver", "ncaa_northdakota", "ncaa_westernmichigan",
             "ncaa_coloradocollege", "ncaa_omaha", "ncaa_arizonastate", "ncaa_stthomas", "ncaa_stcloudstate"}
# CCHA teams (their posts get #CCHA). Not posted until the CCHA pages are made public: this script reads the public page.
CCHA_KEYS = {"ncaa_augustana", "ncaa_bemidjistate", "ncaa_bowlinggreen", "ncaa_ferrisstate", "ncaa_michigantech",
             "ncaa_lakesuperiorstate", "ncaa_minnesotastate", "ncaa_northernmichigan"}
# Hockey East teams (their posts get #HockeyEast).
HE_KEYS = {"ncaa_bostoncollege", "ncaa_bostonuniversity", "ncaa_maine", "ncaa_umass", "ncaa_unh", "ncaa_northeastern",
           "ncaa_providence", "ncaa_vermont"}
# ECAC teams (their posts get #ECAC). Private preview for now: never posted unless ECAC_PUBLIC=true is set.
ECAC_KEYS = {"ncaa_quinnipiac", "ncaa_union", "ncaa_dartmouth", "ncaa_clarkson", "ncaa_rpi", "ncaa_yale", "ncaa_princeton", "ncaa_harvard", "ncaa_cornell", "ncaa_stlawrence", "ncaa_brown"}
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
READ = """() => Object.keys(L).filter(k => k.indexOf('ncaa_') === 0 || k.indexOf('ushl_') === 0).map(k => ({
  key: k, name: (C[k] || [k])[0], game: L[k].game || '',
  F: L[k].F || [], D: L[k].D || [], G: L[k].G || []}))"""


def caption(item):
    d = datetime.date.fromisoformat(item["date_only"])
    when_line = "%s %d" % (d.strftime("%b"), d.day)
    if item.get("local"):
        when, ab = X.local_when(item)
        when_line = "%s %s · %s %d" % (when.strftime("%I:%M %p").lstrip("0"), ab, when.strftime("%b"), when.day)
    tags = ["#NCAAHockey", "#HockeyEast" if item["key"] in HE_KEYS else ("#NCHC" if item["key"] in NCHC_KEYS else ("#CCHA" if item["key"] in CCHA_KEYS else ("#ECAC" if item["key"] in ECAC_KEYS else "#BigTen")))] + (["#" + TAGS[item["key"]]] if TAGS.get(item["key"]) else [])
    if item["key"].startswith("ushl_"): tags = ["#USHL"]   # USHL posts: just #USHL
    return "\U0001F3D2 %s lines %s %s\n%s\n\n%s" % (item["team"], item["vsat"], item["opp"], when_line, " ".join(tags))


X.caption = caption   # post_item() builds its text with this
X.reply_league = lambda item: "USHL" if item["key"].startswith("ushl_") else "NCAA"   # follow-up reply: "<Team> lines and the rest of tonight's NCAA lineups --> topsixhockey.ca"


ESPN_ID = {
    "ncaa_michigan": 130, "ncaa_michiganstate": 127, "ncaa_notredame": 87, "ncaa_ohiostate": 194,
    "ncaa_wisconsin": 275, "ncaa_minnesota": 135, "ncaa_pennstate": 213, "ncaa_minnesotaduluth": 134,
    "ncaa_miamioh": 193, "ncaa_denver": 2172, "ncaa_northdakota": 155, "ncaa_westernmichigan": 2711,
    "ncaa_coloradocollege": 2144, "ncaa_omaha": 2437, "ncaa_arizonastate": 9, "ncaa_stthomas": 2900,
    "ncaa_stcloudstate": 2594,
    "ncaa_bostoncollege": 103, "ncaa_bostonuniversity": 104, "ncaa_maine": 311, "ncaa_umass": 113, "ncaa_unh": 160,
    "ncaa_northeastern": 111, "ncaa_providence": 2507, "ncaa_vermont": 261,
    "ncaa_quinnipiac": 2514, "ncaa_union": 2785, "ncaa_dartmouth": 159, "ncaa_clarkson": 2137, "ncaa_rpi": 2528, "ncaa_yale": 43, "ncaa_princeton": 163, "ncaa_harvard": 108, "ncaa_cornell": 172, "ncaa_stlawrence": 2779, "ncaa_brown": 225,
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


def game_time(item):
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
    for g in games:
        if g.get("Date") != item["date_only"]:
            continue
        if {_ushl_norm(g.get("HomeLongName")), _ushl_norm(g.get("VisitorLongName"))} != {me, opp}:
            continue
        try:
            utc = datetime.datetime.fromisoformat(g["GameDateISO8601"]).astimezone(datetime.timezone.utc)
        except Exception:
            return None
        lab = "CT" if "Chicago" in (g.get("Timezone") or "") else "ET"
        return utc.astimezone(ZoneInfo(ZONE_TZ[lab])), lab
    return None


def add_time(it):
    """Adds the real puck-drop time (local to the rink) so the post says e.g. 7:30 PM CT. No time found -> date only."""
    got = ushl_time(it) if it["key"].startswith("ushl_") else game_time(it)
    if not got:
        print(it["team"], "-> game time not found, posting with the date only")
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
    return {"id": game_id(row["key"], m.group(1), m.group(2), day.isoformat()), "lg": "ushl" if row["key"].startswith("ushl_") else "ncaa", "key": row["key"], "team": row["name"],
            "opp": m.group(2), "vsat": m.group(1), "date_only": day.isoformat(),
            "start": datetime.datetime.combine(day, datetime.time(19, 0), tzinfo=X.ET).isoformat(),
            "entry": {"F": row["F"], "D": row["D"], "G": row["G"]}}


def main(argv):
    posting = os.environ.get("X_POSTING", "").lower() == "true"
    creds = X.creds_from_env()
    src = open(X.INDEX, encoding="utf-8").read()
    colors, caps = X.load_colors(src), X.load_caps(src)
    import shots
    shooter = shots.Shooter().__enter__()
    try:
        items = [i for i in (item_from(r) for r in shooter.page.evaluate(READ)) if i]
        if os.environ.get("HE_PUBLIC", "").lower() != "true":   # Hockey East is private for now: never post it
            items = [i for i in items if i["key"] not in HE_KEYS]
        if os.environ.get("ECAC_PUBLIC", "").lower() != "true":   # ECAC is private for now: never post it
            items = [i for i in items if i["key"] not in ECAC_KEYS]
        by_key = {i["key"]: i for i in items}
        state = X.load(STATE, None)
        mode = argv[0] if argv else ""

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

        todo = [i for i in items if i["id"] not in state]
        if not todo: print("Nothing new to post"); return 0
        if not posting or not creds:
            print("X posting is OFF (needs X_POSTING=true and the four X secrets). Would have posted:", ", ".join(i["team"] for i in todo))
            return 0
        for it in todo:
            add_time(it)
            out, info = X.post_item(it, colors, caps.get(it["key"]), creds, shooter=shooter)
            print(it["team"], "->", out, info)
            if out in ("ok", "dup"): state.append(it["id"])
            elif out in ("limit", "fatal"): break          # try again on the next run
            X.time.sleep(X.PAUSE_S)
        X.save(STATE, state[-500:])
        return 0
    finally:
        try: shooter.__exit__(None, None, None)
        except Exception: pass


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
