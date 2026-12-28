#!/usr/bin/env python3
"""Lineup watchdog: double-checks that lineups go on the site on time, get posted to X, and that the lineup bots are healthy.

Runs every 15 minutes (.github/workflows/watchdog.yml). It never changes the site or posts anything. When it finds a
problem it writes an alert, and the workflow opens a GitHub issue, which GitHub e-mails to the account owner.

Checks
  CHL (OHL, WHL, QMJHL)  every team playing today has its lineup on the site by 15 minutes before puck drop, and every
                         lineup put on the site was posted to X (not dropped, not stuck in the queue).
  NCAA                   every team the site covers that plays today (NCAA.com scoreboard) has that game's lineup on
                         the site by 15 minutes before puck drop.
  NCAA and USHL          every lineup on the site for today was posted to X within 30 minutes.
  Bots                   the lineup workflows ran recently and are not failing, and their logs show no spending-cap,
                         credit or posting-limit problems and no lineups waiting for review.

  python lineups/watchdog.py             normal check
  python lineups/watchdog.py --summary   nightly summary of the day that just ended (always opens an issue)

Each problem is reported once; bot problems are reported again after 3 hours if they continue.
PWHL                   every PWHL team playing today (HockeyTech scorebar) has that game's lineup on the site by 15 minutes before
                         puck drop; X posting is only checked for games from Dec 13, 2026 on.
Teams listed in lineups/watchdog_mute.json (e.g. ["ncaa_maine"]) are skipped by the "no lineup yet" check, for teams
that never post full lines.
"""
import datetime, hashlib, json, os, re, subprocess, sys, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import update_lineups as U   # HockeyTech feed helpers and CHL team keys (its main() does not run on import)
import ncaa_live              # canon(): NCAA.com team -> the slug the site uses

ET = ZoneInfo("America/Toronto")
STATE = os.path.join(ROOT, ".watchdog", "state.json")   # kept between runs by the workflow cache, never committed
OUT = os.environ.get("RUNNER_TEMP") or "/tmp"
REPO = os.environ.get("GITHUB_REPOSITORY", "TopSixHockey/top-six-fantasy")
INDEX = os.path.join(ROOT, "index.html")
IND_KEYS = {"ncaa_alaska", "ncaa_liu", "ncaa_lindenwood"}   # independents are on the site but never posted to X (owner decision, same as post_ncaa.py)
PWHL_X_START = "2026-12-13"   # PWHL lineups are posted to X only from this day on (same date as post_ncaa.py)
MISSING_MIN = 15     # a lineup should be on the site this many minutes before puck drop
POST_MIN = 30        # ... and posted to X within this many minutes of being on the site
QUEUE_MIN = 30       # a CHL X-queue item older than this is stuck
REALERT_H = 3        # bot problems are reported again after this many hours if they continue
NCAA_HASH = "4bcb5e6432fa9da365c0c19af01b1f9015cc7eb5c21e7af2dba308784a166df7"   # NCAA.com scoreboard query (as in ncaa_live.py)
MONTHS = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
# workflow file -> (name used in alerts, longest normal gap between runs in minutes, Eastern hours when it should run)
WORKFLOWS = {
    # The CHL bot only runs every 10 minutes from about 6 AM to midnight ET (two runs overnight, which GitHub sometimes delays), so it is only checked from 7 AM.
    "update-lineups.yml": ("CHL lineup bot (Update lineups)", 60, (7, 24)),
    "ncaa-lines-watch.yml": ("NCAA lineup reader (NCAA lines watcher)", 25, (11, 24)),
    "post-ncaa-x.yml": ("NCAA X poster (Post NCAA lineups to X)", None, (11, 24)),   # no gap check: it runs on every lineup push, and GitHub often skips its 15-minute schedule when nothing is waiting (false alarm Dec 13, 2026). Lineups not posted within POST_MIN are still reported, and so are failing runs.
    "nightly-stats.yml": ("Nightly stats (USHL, NCAA, PWHL)", 1700, (6, 24)),
}
# Prices for the nightly spending estimate (USD). X: docs.x.com/x-api/getting-started/pricing. Claude Sonnet 5.5: per million tokens.
X_READ, X_POST, X_POST_URL = 0.005, 0.025, 0.025   # this account is billed $0.015 + $0.01 per post (replies too); reads $0.005 per post or image
CLAUDE_IN, CLAUDE_OUT = 2.00, 10.00
OPUS_IN, OPUS_OUT = 4.00, 20.00   # second reading of each lineup (Claude Opus 5.5)
HAIKU_IN, HAIKU_OUT = 0.10, 0.50   # quick first look at each photo (Claude Haiku 5.5, prompts under 100K tokens)
# text in a bot's log -> what it means for you
SIGNS = [
    (r"spend[- ]cap", "The X API monthly spending cap was reached: nothing can be read from or posted to X until it is raised (X developer console)."),
    (r"credit balance is too low", "Claude API credits ran out: the NCAA lineup reader cannot read lineup graphics until credits are added (console.anthropic.com)."),
    (r"not permitted to access this feature|usage[- ]?cap(ped)?\b", "X refused to post (posting limit on the account)."),
    (r"giving up on ", "The CHL X poster gave up on a post after several tries."),
]


# ---------------------------------------------------------------- helpers
def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def t_et(dt):
    return dt.astimezone(ET).strftime("%I:%M %p ET").lstrip("0")


def ago(dt, now):
    return int((now - dt).total_seconds() // 60)


def game_id(key, vsat, opp, day):   # same id post_ncaa.py uses for its "already posted" list
    return "ncaa:%s:%s" % (key, hashlib.sha1(("%s|%s|%s" % (vsat, opp, day)).encode("utf-8")).hexdigest()[:8])


def parse_game(line):
    """'Last game: <b>at Denver</b> · Dec 5, 2026' -> ("at", "Denver", date) or None."""
    m = re.search(r"<b>(vs|at) (.*?)</b>\s*(?:·|\\u00b7|&middot;)\s*([A-Z][a-z]{2}) (\d{1,2}), (\d{4})", line or "")
    if not m:
        return None
    return m.group(1), m.group(2), datetime.date(int(m.group(5)), MONTHS[m.group(3)], int(m.group(4)))


def site_rows(src):
    """team key -> (team name, game line) for every NCAA and USHL team on the page."""
    names, games = {}, {}
    for m in re.finditer(r'["\']?\b((?:ncaa|ushl|pwhl)_[a-z0-9]+)["\']?\s*:\s*\[\s*"([^"]+)"', src):
        names.setdefault(m.group(1), m.group(2))
    for pat in (r'\bL\.((?:ncaa|ushl|pwhl)_[a-z0-9]+) = \{ game: "([^"]*)"',                       # Big Ten
                r'"((?:ncaa|ushl|pwhl)_[a-z0-9]+)":\{"game":"([^"]*)"',                             # USHL
                r'"k":"((?:ncaa|ushl|pwhl)_[a-z0-9]+)",(?:"[a-z]+":"[^"]*",){0,4}"game":"([^"]*)"'):  # other conferences
        for m in re.finditer(pat, src):
            games.setdefault(m.group(1), m.group(2))
    return {k: (names.get(k, k), g) for k, g in games.items()}


def ncaa_contests(day):
    q = "https://sdataprod.ncaa.com/?" + urllib.parse.urlencode({
        "meta": "GetContests_web",
        "extensions": json.dumps({"persistedQuery": {"version": 1, "sha256Hash": NCAA_HASH}}, separators=(",", ":")),
        "queryName": "GetContests_web",
        "variables": json.dumps({"sportCode": "MIH", "division": 1, "seasonYear": day.year if day.month >= 8 else day.year - 1,
                                 "contestDate": day.strftime("%m/%d/%Y"), "week": None}, separators=(",", ":"))})
    req = urllib.request.Request(q, headers={"User-Agent": "TopSixHockey-watchdog (topsixhockey.ca)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return (json.loads(r.read()).get("data") or {}).get("contests") or []


def ncseo(src):
    """site key -> NCAA.com slug, from the page's own NCSEO map (the same one the live scores use)."""
    m = re.search(r"var NCSEO = \{([^}]*)\}", src)
    return dict(re.findall(r'(ncaa_[a-z0-9]+): "([^"]+)"', m.group(1))) if m else {}


def usd_cad():
    """(rate, date) of the Bank of Canada's latest USD/CAD rate, or (None, None)."""
    try:
        req = urllib.request.Request("https://www.bankofcanada.ca/valet/observations/FXUSDCAD/json?recent=1",
                                     headers={"User-Agent": "TopSixHockey-watchdog (topsixhockey.ca)", "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            o = json.loads(r.read())["observations"][-1]
        return float(o["FXUSDCAD"]["v"]), o["d"]
    except Exception as e:
        print("USD/CAD rate lookup failed:", e)
        return None, None


def gh_api(path):
    req = urllib.request.Request("https://api.github.com/repos/%s/%s" % (REPO, path),
                                 headers={"Authorization": "Bearer " + os.environ.get("GH_TOKEN", ""), "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def run_log(run_id):
    try:
        return subprocess.run(["gh", "run", "view", str(run_id), "--repo", REPO, "--log"], capture_output=True, text=True, timeout=120).stdout
    except Exception as e:
        print("could not read the log of run", run_id, e)
        return ""


def iso(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


# ---------------------------------------------------------------- the checks
def check_chl(now, alerts, report):
    st = load(os.path.join(HERE, "state.json"), {})
    posted = set(load(os.path.join(HERE, "x_posted.json"), []))
    queue = load(os.path.join(HERE, "x_queue.json"), [])
    queued = {q.get("id"): q for q in queue}
    for q in queue:
        try:
            age = ago(datetime.datetime.fromisoformat(q["queued"]), now)
        except Exception:
            continue
        if age > QUEUE_MIN:
            alerts.append(("queue:" + q.get("id", ""), "%s lineup has been waiting %d minutes to be posted to X (tries so far: %s)."
                           % (q.get("team"), age, q.get("tries", 0))))
    for lg, cfg in U.LEAGUES.items():
        try:
            games = U.feed(cfg["client"], "schedule", season_id=cfg["season"], team_id=0, league_id=cfg["league_id"])["Schedule"]
        except Exception as e:
            print(lg, "schedule fetch failed:", e)
            continue
        for g in games:
            if g.get("date_played") != now.date().isoformat():
                continue
            start, final = U.game_start(g), g.get("final") == "1"
            for side, tname, opp, vsat in (("home", g["home_team_name"], g["visiting_team_name"], "vs"),
                                           ("away", g["visiting_team_name"], g["home_team_name"], "at")):
                if not U.team_key(tname, lg):
                    continue
                sk = "%s:%s:%s" % (lg, g["game_id"], side)
                done = (st.get(sk) or {}).get("done")
                what = "%s %s %s (%s, %s)" % (tname, vsat, opp, cfg["label"], t_et(start))
                report.append({"lg": cfg["label"], "team": tname, "game": what, "start": start.isoformat(), "on_site": bool(done),
                               "posted": sk in posted, "final": final})
                if not done and now >= start - datetime.timedelta(minutes=MISSING_MIN):
                    alerts.append(("missing:" + sk, "No lineup on the site yet: %s. The league's lineup card has not been read." % what))
                elif done and not final and sk not in posted and sk not in queued:
                    alerts.append(("dropped:" + sk, "Lineup is on the site but was never posted to X (not in the queue either): %s." % what))


def check_ncaa(now, alerts, report, state, mute):
    src = open(INDEX, encoding="utf-8").read()
    rows = site_rows(src)
    posted = set(load(os.path.join(HERE, "ncaa_x_posted.json"), []))
    today = now.date()
    first = state.setdefault("first_unposted", {})
    for key, (name, line) in rows.items():
        g = parse_game(line)
        if not g or g[2] != today:
            continue
        if key in IND_KEYS:
            continue
        if key.startswith("ushl_") and key not in ("ushl_usntdp17", "ushl_usntdp18"):   # USHL: X posts only for the U17/U18 US NTDP teams (owner decision, Dec 16, 2026)
            continue
        if key.startswith("pwhl_") and g[2].isoformat() < PWHL_X_START:   # no PWHL X posts before this day (owner decision)
            continue
        gid = game_id(key, g[0], g[1], g[2].isoformat())
        if gid in posted:
            first.pop(gid, None)
            continue
        seen = first.setdefault(gid, now.isoformat())
        if ago(datetime.datetime.fromisoformat(seen), now) >= POST_MIN:
            alerts.append(("unposted:" + gid, "%s lineup (%s %s) has been on the site %d+ minutes but is not posted to X yet."
                           % (name, g[0], g[1], ago(datetime.datetime.fromisoformat(seen), now))))
    try:
        contests = ncaa_contests(today)
    except Exception as e:
        print("NCAA.com scoreboard failed:", e)
        return
    by_slug = {v: k for k, v in ncseo(src).items() if k in rows}
    for c in contests:
        if not str(c.get("startTimeEpoch") or "").isdigit():
            continue
        start = datetime.datetime.fromtimestamp(int(c["startTimeEpoch"]), datetime.timezone.utc).astimezone(ET)
        ts = c.get("teams") or []
        for t in ts:
            key = by_slug.get(ncaa_live.canon(t))
            if not key:
                continue
            opp = next((o.get("nameShort") for o in ts if o is not t), "?")
            name, line = rows[key]
            g = parse_game(line)
            have = bool(g and g[2] == today)
            gid = game_id(key, g[0], g[1], g[2].isoformat()) if have else None
            report.append({"lg": "NCAA", "team": name, "game": "%s %s %s (%s)" % (name, "vs" if t.get("isHome") else "at", opp, t_et(start)),
                           "start": start.isoformat(), "on_site": have, "posted": bool(gid and gid in posted), "final": c.get("gameState") == "F"})
            if not have and key not in mute and now >= start - datetime.timedelta(minutes=MISSING_MIN):
                alerts.append(("missing:%s:%s" % (key, today), "No lineup on the site yet: %s %s %s (%s). The team has not posted lines on X, or the reader missed them."
                               % (name, "vs" if t.get("isHome") else "at", opp, t_et(start))))


def _plain(s):
    import unicodedata
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower())


def check_pwhl(now, alerts, report, mute):
    """Every PWHL team playing today (HockeyTech scorebar) has that game's lineup on the site by 15 minutes before puck drop."""
    src = open(INDEX, encoding="utf-8").read()
    rows = {k: v for k, v in site_rows(src).items() if k.startswith("pwhl_")}
    posted = set(load(os.path.join(HERE, "ncaa_x_posted.json"), []))
    today = now.date()
    url = ("https://lscluster.hockeytech.com/feed/index.php?feed=modulekit&view=scorebar&numberofdaysahead=1&numberofdaysback=1"
           "&key=446521baf8c38984&client_code=pwhl&lang=en&fmt=json")
    req = urllib.request.Request(url, headers={"User-Agent": "TopSixHockey-watchdog (topsixhockey.ca)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        t = r.read().decode("utf-8", "replace").strip()
    d = json.loads(t[1:-1] if t.startswith("(") else t)
    games = (d.get("SiteKit") or d).get("Scorebar") or []
    by_name = {_plain(v[0]): k for k, v in rows.items()}
    for g in games:
        if g.get("Date") != today.isoformat():
            continue
        try:
            start = datetime.datetime.fromisoformat(g["GameDateISO8601"]).astimezone(ET)
        except Exception:
            continue
        final = "final" in str(g.get("GameStatusString") or g.get("GameStatus") or "").lower()
        h, v = g.get("HomeLongName"), g.get("VisitorLongName")
        for me, opp, vsat in ((h, v, "vs"), (v, h, "at")):
            key = by_name.get(_plain(me))
            if not key:
                continue
            name, line = rows[key]
            pg = parse_game(line)
            have = bool(pg and pg[2] == today)
            gid = game_id(key, pg[0], pg[1], pg[2].isoformat()) if have else None
            report.append({"lg": "PWHL", "team": name, "game": "%s %s %s (%s)" % (name, vsat, opp, t_et(start)), "start": start.isoformat(),
                           "on_site": have, "posted": bool(gid and gid in posted), "final": final})
            if not have and key not in mute and start - datetime.timedelta(minutes=MISSING_MIN) <= now < start + datetime.timedelta(hours=3):
                alerts.append(("missing:%s:%s" % (key, today), "No lineup on the site yet: %s %s %s (%s). The team has not posted lines on X, or the reader missed them."
                               % (name, vsat, opp, t_et(start))))


def check_ushl(now, alerts, report):
    """Today's USHL games (HockeyTech scorebar) for the nightly summary: whether each team's lineup is on the site, and for
    the U17/U18 NTDP teams (the only USHL teams posted to X) whether it was posted. No alerts: several USHL teams post lines rarely."""
    src = open(INDEX, encoding="utf-8").read()
    rows = {k: v for k, v in site_rows(src).items() if k.startswith("ushl_")}
    posted = set(load(os.path.join(HERE, "ncaa_x_posted.json"), []))
    today = now.date()
    url = ("https://lscluster.hockeytech.com/feed/index.php?feed=modulekit&view=scorebar&numberofdaysahead=1&numberofdaysback=1"
           "&key=e828f89b243dc43f&client_code=ushl&lang=en&fmt=json")
    req = urllib.request.Request(url, headers={"User-Agent": "TopSixHockey-watchdog (topsixhockey.ca)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        t = r.read().decode("utf-8", "replace").strip()
    d = json.loads(t[1:-1] if t.startswith("(") else t)
    games = (d.get("SiteKit") or d).get("Scorebar") or []

    def key_of(team):
        n = _plain(team)
        if "ntdp" in n or "nationalteam" in n or "usa" == n[:3]:   # the feed says just "USA Hockey NTDP": use the NTDP team whose lineup is for today
            if "17" in n or "18" in n:
                return "ushl_usntdp17" if "17" in n else "ushl_usntdp18"
            today_ = [k for k in ("ushl_usntdp18", "ushl_usntdp17") if k in rows and (parse_game(rows[k][1]) or [None] * 3)[2] == today]
            return today_[0] if len(today_) == 1 else "ushl_usntdp18"
        hits = [k for k, v in rows.items() if "ntdp" not in k and (_plain(v[0]) in n or n in _plain(v[0]))]
        return hits[0] if len(hits) == 1 else None
    for g in games:
        if g.get("Date") != today.isoformat():
            continue
        try:
            start = datetime.datetime.fromisoformat(g["GameDateISO8601"]).astimezone(ET)
        except Exception:
            continue
        final = "final" in str(g.get("GameStatusString") or g.get("GameStatus") or "").lower()
        h, v = g.get("HomeLongName"), g.get("VisitorLongName")
        for me, opp, vsat in ((h, v, "vs"), (v, h, "at")):
            key = key_of(me)
            if not key or key not in rows:
                continue
            name, line = rows[key]
            pg = parse_game(line)
            have = bool(pg and pg[2] == today)
            gid = game_id(key, pg[0], pg[1], pg[2].isoformat()) if have else None
            report.append({"lg": "USHL", "team": name, "game": "%s %s %s (%s)" % (name, vsat, opp, t_et(start)), "start": start.isoformat(),
                           "on_site": have, "posted": bool(gid and gid in posted), "final": final,
                           "xoff": key not in ("ushl_usntdp17", "ushl_usntdp18")})


def check_bots(now, alerts, state):
    scanned = set(state.get("scanned", []))
    oldest = min(scanned) if scanned else 0   # runs older than anything remembered were counted long ago (or are too old to matter)
    budget = [60]   # at most this many run logs per watchdog run (each takes a few seconds); the rest are read on the next run
    for wf, (label, gap, (h0, h1)) in WORKFLOWS.items():
        try:
            runs = gh_api("actions/workflows/%s/runs?per_page=100" % wf).get("workflow_runs", [])   # 100, not 12: GitHub can skip watchdog runs for hours while the bots keep running, and every run's costs must be counted
        except Exception as e:
            print("could not list runs of", wf, e)
            continue
        for pg in (2, 3):   # a long gap: keep reading back until we reach runs already counted
            if not runs or runs[-1]["id"] in scanned or runs[-1]["id"] < oldest:
                break
            try:
                runs += gh_api("actions/workflows/%s/runs?per_page=100&page=%d" % (wf, pg)).get("workflow_runs", [])
            except Exception:
                break
        if not runs:
            continue
        newest = iso(runs[0]["created_at"]).astimezone(ET)
        warm = now.hour > h0 or now.minute >= 45        # give each bot time to start up in the morning
        if gap and h0 <= now.hour < h1 and warm and ago(newest, now) > gap:
            alerts.append(("bot:stale:" + wf, "%s has not run for %d minutes (last run %s)." % (label, ago(newest, now), t_et(newest))))
        done = [r for r in runs if r.get("status") == "completed"]
        if len(done) >= 2 and all(r.get("conclusion") == "failure" for r in done[:2]):
            alerts.append(("bot:failing:" + wf, "%s failed its last two runs: %s" % (label, done[0].get("html_url"))))
        for r in done:
            if r["id"] in scanned or r["id"] < oldest:
                continue
            if budget[0] <= 0:
                continue
            budget[0] -= 1
            scanned.add(r["id"])
            log = run_log(r["id"])
            # what this run cost (for the nightly summary): X reads, X posts and link replies, Claude tokens
            c = state.setdefault("cost", {}).setdefault(str(iso(r["created_at"]).astimezone(ET).date()), {})
            for a, b in re.findall(r"Claude tokens: (\d+) in / (\d+) out", log):
                c["tok_in"] = c.get("tok_in", 0) + int(a)
                c["tok_out"] = c.get("tok_out", 0) + int(b)
            for a, b in re.findall(r"Screen tokens \([^)]*\): (\d+) in / (\d+) out", log):
                c["haiku_in"] = c.get("haiku_in", 0) + int(a)
                c["haiku_out"] = c.get("haiku_out", 0) + int(b)
            for a, b in re.findall(r"Second-read tokens \([^)]*\): (\d+) in / (\d+) out", log):
                c["opus_in"] = c.get("opus_in", 0) + int(a)
                c["opus_out"] = c.get("opus_out", 0) + int(b)
            c["x_reads"] = c.get("x_reads", 0) + sum(int(x) for x in re.findall(r"X (?:posts|media) read: (\d+)", log))
            c["x_posts"] = c.get("x_posts", 0) + len(re.findall(r" -> ok \d+", log))
            c["x_replies"] = c.get("x_replies", 0) + len(re.findall(r"reply -> \d+", log))
            for lg, kv in re.findall(r"League cost (\w+): ([^\n]*)", log):   # per-league reads and tokens from the lineup reader
                dl = c.setdefault("lg", {}).setdefault(lg.upper(), {})
                for k, v in re.findall(r"(\w+)=(\d+)", kv):
                    dl[k] = dl.get(k, 0) + int(v)
            if ago(iso(r["created_at"]).astimezone(ET), now) > 360:
                continue   # an old run read late (after a long gap): count its costs, but its problems were for hours ago
            for pat, meaning in SIGNS:
                if re.search(pat, log, re.I):
                    alerts.append(("bot:sign:%s:%s" % (wf, pat), "%s: %s (%s)" % (label, meaning, r.get("html_url"))))
            for m in re.finditer(r"SECOND READ MISMATCH ((?:ncaa|ushl|pwhl)_[a-z0-9]+) \| (.*?) \| (\S*)", log):
                alerts.append(("second:%s:%s" % (m.group(1), m.group(3) or now.date()),
                               "%s: a second reading of the lineup graphic (Claude Opus) disagrees with what went on the site: %s. "
                               "The lineup is already on the site and X; check it against the post: %s" % (m.group(1), m.group(2), m.group(3) or "(no link)")))
            for m in re.finditer(r"\b((?:ncaa|ushl|pwhl)_[a-z0-9]+)\s+NEEDS REVIEW\s+(.+)", log):
                alerts.append(("review:%s:%s" % (m.group(1), now.date()), "%s: lineup found but not put on the site (%s). It needs a person to check it."
                               % (m.group(1), m.group(2).strip()[:120])))
    state["scanned"] = sorted(scanned)[-6000:]   # several days of runs: a run that dropped off this list would be counted twice


# ---------------------------------------------------------------- output

X_ACCOUNT = "TopSixHockey6"


def _enc(s):
    return urllib.parse.quote(str(s), safe="~")


def _oauth1(method, url, params):
    """OAuth 1.0a user-context header (the same four X secrets the posting bots use), needed to read a post's private numbers."""
    import base64, hmac, time, uuid
    ck, cs, tok, ts = (os.environ.get(k, "") for k in ("X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_TOKEN_SECRET"))
    p = {"oauth_consumer_key": ck, "oauth_nonce": uuid.uuid4().hex, "oauth_signature_method": "HMAC-SHA1",
         "oauth_timestamp": str(int(time.time())), "oauth_token": tok, "oauth_version": "1.0"}
    allp = dict(p)
    allp.update(params)
    base = "&".join([method.upper(), _enc(url), _enc("&".join("%s=%s" % (_enc(k), _enc(v)) for k, v in sorted(allp.items())))])
    p["oauth_signature"] = base64.b64encode(hmac.new(("%s&%s" % (_enc(cs), _enc(ts))).encode(), base.encode(), hashlib.sha1).digest()).decode()
    return "OAuth " + ", ".join('%s="%s"' % (_enc(k), _enc(v)) for k, v in sorted(p.items()))


def _x_get(path, params):
    url = "https://api.x.com/2" + path
    q = "&".join("%s=%s" % (_enc(k), _enc(v)) for k, v in params.items())
    req = urllib.request.Request(url + ("?" + q if q else ""), headers={"Authorization": _oauth1("GET", url, params), "User-Agent": "TopSixWatchdog"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def top_posts(day, n=5):
    """Markdown lines: the n lineup posts with the most views between 6 AM ET on 'day' and 6 AM ET the next day (fewer if fewer were
    posted), then the totals (views, likes, reposts, profile visits, detail expands) over all that day's lineup posts.
    Read from the account's own X timeline. Never raises: a problem is reported in the text."""
    if not os.environ.get("X_API_KEY") or not os.environ.get("X_ACCESS_TOKEN"):
        return ["- Not available: the X secrets are not set for this workflow."]
    try:
        start = datetime.datetime.combine(day, datetime.time(6, 0), tzinfo=ET)
        end = start + datetime.timedelta(days=1)
        uid = _x_get("/users/me", {})["data"]["id"]
        private = True
        posts, token = [], None
        for _ in range(3):
            p = {"max_results": 100, "exclude": "replies,retweets",
                 "tweet.fields": "created_at,public_metrics,non_public_metrics,organic_metrics",
                 "start_time": start.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "end_time": end.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
            if token:
                p["pagination_token"] = token
            try:
                j = _x_get("/users/%s/tweets" % uid, p)
            except urllib.error.HTTPError:
                if not private:
                    raise
                private = False                      # the private numbers were refused: fall back to the public ones
                p["tweet.fields"] = "created_at,public_metrics"
                j = _x_get("/users/%s/tweets" % uid, p)
            posts += j.get("data", [])
            token = (j.get("meta") or {}).get("next_token")
            if not token:
                break
        posts = [x for x in posts if "lines" in (x.get("text") or "").split("\n")[0]]   # lineup posts: "<team> lines vs/at <opp>"
        if not posts:
            return ["- No lineup posts were found on X for this day."]

        # shares and detail expands come only from X's separate post-analytics request (GET /2/tweets/analytics)
        an, an_err = {}, ""
        try:
            fmt = "%Y-%m-%dT%H:%M:%SZ"
            now_utc = datetime.datetime.now(datetime.timezone.utc)
            ids = [str(x["id"]) for x in posts]
            for i in range(0, len(ids), 100):
                j = _x_get("/tweets/analytics", {"ids": ",".join(ids[i:i + 100]),
                                                 "start_time": start.astimezone(datetime.timezone.utc).strftime(fmt),
                                                 "end_time": now_utc.strftime(fmt), "granularity": "total",
                                                 "analytics.fields": "id,shares,detail_expands,timestamped_metrics"})
                for a in j.get("data") or []:
                    an[str(a.get("id"))] = a
                if not j.get("data") and j.get("errors"):
                    e0 = j["errors"][0]
                    an_err = str(e0.get("detail") or e0.get("title") or e0)[:160]
        except urllib.error.HTTPError as e:
            try:
                body = e.read().decode("utf-8", "replace")
            except Exception:
                body = ""
            an_err = ("HTTP %s %s" % (e.code, body)).strip()[:160]
        except Exception as e:
            an_err = str(e)[:160]

        def anum(x, key):
            a = an.get(str(x["id"]))
            if not a:
                return 0
            v = a.get(key)
            if v is None:
                v = sum(((b.get("metrics") or {}).get(key) or 0) for b in (a.get("timestamped_metrics") or []))
            return v or 0
        why = ("X refused the analytics request: %s" % an_err) if an_err else "X's analytics request returned nothing for these posts"

        def num(x, key):
            pub, npm, org = x.get("public_metrics") or {}, x.get("non_public_metrics") or {}, x.get("organic_metrics") or {}
            for d in (npm, org, pub):
                if key in d:
                    return d[key]
            return 0

        def views(x):
            return num(x, "impression_count")
        posts.sort(key=lambda x: -views(x))
        out = []
        for i, x in enumerate(posts[:n], 1):
            title = (x.get("text") or "").split("\n")[0].replace("\U0001F3D2", "").strip()
            out.append("%d. **%s** - %s views, %s likes, %s reposts ([post](https://x.com/%s/status/%s))"
                       % (i, title, format(views(x), ","), num(x, "like_count"), num(x, "retweet_count"), X_ACCOUNT, x["id"]))
        out.append("")
        out.append("### Totals across all %d lineup posts" % len(posts))
        out.append("- **Views:** %s" % format(sum(views(x) for x in posts), ","))
        out.append("- **Likes:** %s" % format(sum(num(x, "like_count") for x in posts), ","))
        out.append("- **Reposts:** %s" % format(sum(num(x, "retweet_count") for x in posts), ","))
        out.append("- **Bookmarks:** %s" % format(sum(num(x, "bookmark_count") for x in posts), ","))
        sh = sorted({k for x in posts for d in (x.get("public_metrics") or {}, x.get("non_public_metrics") or {}, x.get("organic_metrics") or {}) for k in d if "share" in k})
        if an:
            out.append("- **Shares:** %s" % format(sum(anum(x, "shares") for x in posts), ","))
        elif sh:
            out.append("- **Shares:** %s" % format(sum(num(x, k) for x in posts for k in sh), ","))
        else:
            out.append("- **Shares:** not available (%s)" % why)
        if private:
            out.append("- **Profile visits:** %s" % format(sum(num(x, "user_profile_clicks") for x in posts), ","))
            ex = [k for x in posts for d in (x.get("non_public_metrics") or {}, x.get("organic_metrics") or {}) for k in d if "expand" in k]
            if an:
                out.append("- **Detail expands:** %s" % format(sum(anum(x, "detail_expands") for x in posts), ","))
            elif ex:
                out.append("- **Detail expands:** %s" % format(sum(num(x, k) for x in posts for k in set(ex)), ","))
            else:
                out.append("- **Detail expands:** not available (%s)" % why)
        else:
            out.append("- **Profile visits:** not available (X refused the private numbers for this account)")
            out.append("- **Detail expands:** %s" % (format(sum(anum(x, "detail_expands") for x in posts), ",") if an else "not available (%s)" % why))
        return out
    except Exception as e:
        return ["- Could not read the posts' numbers from X: %s" % str(e)[:200]]


def write_issue(title, body):
    with open(os.path.join(OUT, "watchdog_title.txt"), "w", encoding="utf-8") as f:
        f.write(title)
    with open(os.path.join(OUT, "watchdog_body.md"), "w", encoding="utf-8") as f:
        f.write(body)
    print(title)
    print(body)


def main(argv):
    now = datetime.datetime.now(ET)
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    state = load(STATE, {})
    mute = set(load(os.path.join(HERE, "watchdog_mute.json"), []))

    if argv and argv[0] == "--summary":
        day = (now - datetime.timedelta(hours=6)).date()
        if len(argv) > 1 and argv[1]:
            day = datetime.date.fromisoformat(argv[1])   # a chosen day, e.g. to re-send a missed summary
        log = [x for x in state.get("log", []) if x.get("day") == str(day)]
        games = [g for g in state.get("games", {}).values() if g.get("day") == str(day)]
        lines = ["Nightly lineup summary for **%s**." % day.strftime("%A, %B %-d"), ""]
        if games:
            for lg in sorted({g["lg"] for g in games}):
                gl = sorted([g for g in games if g["lg"] == lg], key=lambda g: g["start"])
                on, po = sum(g["on_site"] for g in gl), sum(g["posted"] for g in gl)
                lines.append("### %s: %d of %d lineups on the site, %d posted to X%s" % (lg, on, len(gl), po,
                             " (only the U17 and U18 NTDP teams are posted to X)" if lg == "USHL" else ""))
                for g in gl:
                    mark = "posted" if g["posted"] else ("on the site (website only, no X post)" if g["on_site"] and g.get("xoff") else
                                                         "on the site, not posted" if g["on_site"] else "no lineup")
                    lines.append("- %s: %s" % (g["game"], mark))
                lines.append("")
        else:
            lines += ["No games were recorded for this day.", ""]
        lines += ["### Top 5 most-viewed lineup posts on X"] + top_posts(day) + [""]
        c = state.get("cost", {}).get(str(day), {})
        xr, xp, xu = c.get("x_reads", 0) * X_READ, c.get("x_posts", 0) * X_POST, c.get("x_replies", 0) * X_POST_URL
        ci, co = c.get("tok_in", 0) / 1e6 * CLAUDE_IN, c.get("tok_out", 0) / 1e6 * CLAUDE_OUT
        ci += c.get("opus_in", 0) / 1e6 * OPUS_IN
        co += c.get("opus_out", 0) / 1e6 * OPUS_OUT
        ci += c.get("haiku_in", 0) / 1e6 * HAIKU_IN
        co += c.get("haiku_out", 0) / 1e6 * HAIKU_OUT
        rate, rdate = usd_cad()
        cur, fx = ("C$", rate) if rate else ("US$", 1.0)   # amounts in Canadian dollars (both services bill in US dollars)
        lines += ["### Spending (estimated from the bots' logs)",
                  "- **X: %s%.2f**: %d lineup posts (%s%.2f), %d link replies (%s%.2f), %d team posts and images read (%s%.2f)"
                  % (cur, (xr + xp + xu) * fx, c.get("x_posts", 0), cur, xp * fx, c.get("x_replies", 0), cur, xu * fx, c.get("x_reads", 0), cur, xr * fx),
                  "- **Claude: %s%.2f**: reading lineup graphics (%s tokens in, %s out) and second readings by Opus (%s in, %s out)"
                  % (cur, (ci + co) * fx, format(c.get("tok_in", 0), ","), format(c.get("tok_out", 0), ","), format(c.get("opus_in", 0), ","), format(c.get("opus_out", 0), ",")),
                  "- **Total: %s%.2f**" % (cur, (xr + xp + xu + ci + co) * fx),
                  "", ("Converted at the Bank of Canada rate of %.4f (%s). " % (rate, rdate) if rate else "The exchange rate could not be read, so these are US dollars. ")
                  + "Actual charges are in the X developer console and the Claude console.", ""]
        # per league: the reader's X reads and Claude tokens, plus each league's lineup posts (and their link replies)
        per = {}
        for lg, dl in c.get("lg", {}).items():
            per[lg] = (dl.get("reads", 0) * X_READ + dl.get("tok_in", 0) / 1e6 * CLAUDE_IN + dl.get("tok_out", 0) / 1e6 * CLAUDE_OUT
                       + dl.get("haiku_in", 0) / 1e6 * HAIKU_IN + dl.get("haiku_out", 0) / 1e6 * HAIKU_OUT
                       + dl.get("opus_in", 0) / 1e6 * OPUS_IN + dl.get("opus_out", 0) / 1e6 * OPUS_OUT)
        npost = {}
        for g in games:
            if g.get("posted"):
                npost[g["lg"].upper()] = npost.get(g["lg"].upper(), 0) + 1
        tp = sum(npost.values())
        rshare = min(1.0, c.get("x_replies", 0) / float(tp)) if tp else 0
        for lg, n in npost.items():
            per[lg] = per.get(lg, 0) + n * X_POST + n * rshare * X_POST_URL
        if per:
            other = (xr + xp + xu + ci + co) - sum(per.values())
            lines.append("### Spending by league (estimated)")
            for lg, v in sorted(per.items(), key=lambda kv: -kv[1]):
                lines.append("- **%s: %s%.2f**%s" % ({"WJC": "World Juniors"}.get(lg, lg), cur, v * fx,
                             " (%d lineup posts)" % npost[lg] if npost.get(lg) else ""))
            if other > 0.005:
                lines.append("- Other (jobs not tied to one league): %s%.2f" % (cur, other * fx))
            lines += ["", "Each league's share of X reads and Claude use is counted from the lineup reader; posts are counted per lineup posted.", ""]
        lines.append("### Problems reported during the day")
        lines += ["- %s %s" % (x["t"], x["msg"]) for x in log] or ["- none"]
        write_issue("Lineup watchdog: nightly summary for %s" % day.strftime("%b %-d"), "\n".join(lines) + "\n")
        return 0

    alerts, report = [], []
    for name, fn, args in (("CHL", check_chl, (now, alerts, report)), ("NCAA", check_ncaa, (now, alerts, report, state, mute)),
                           ("PWHL", check_pwhl, (now, alerts, report, mute)), ("USHL", check_ushl, (now, alerts, report)),
                           ("bots", check_bots, (now, alerts, state))):
        try:
            fn(*args)
        except Exception as e:
            print("%s check failed: %s" % (name, e))
            alerts.append(("watchdog:%s:%s" % (name, now.date()), "The watchdog's own %s check failed: %s" % (name, str(e)[:200])))

    # remember today's games for the nightly summary
    gm = state.setdefault("games", {})
    for r in report:
        k = "%s|%s" % (r["game"], now.date())
        old = gm.get(k, {})
        gm[k] = dict(r, day=str(now.date()), on_site=r["on_site"] or old.get("on_site", False), posted=r["posted"] or old.get("posted", False))

    # report each problem once (bot problems again after REALERT_H hours)
    sent = state.setdefault("alerted", {})
    new = []
    for key, msg in alerts:
        last = sent.get(key)
        again = key.startswith("bot:") and last and ago(datetime.datetime.fromisoformat(last), now) >= REALERT_H * 60
        if last and not again:
            continue
        sent[key] = now.isoformat()
        new.append(msg)
        state.setdefault("log", []).append({"day": str(now.date()), "t": now.strftime("%I:%M %p").lstrip("0"), "msg": msg})

    # forget old things
    cut = now - datetime.timedelta(days=3)
    state["alerted"] = {k: v for k, v in sent.items() if datetime.datetime.fromisoformat(v) > cut}
    state["first_unposted"] = {k: v for k, v in state.get("first_unposted", {}).items() if datetime.datetime.fromisoformat(v) > cut}
    state["log"] = [x for x in state.get("log", []) if x["day"] >= str(cut.date())]
    state["games"] = {k: v for k, v in gm.items() if v["day"] >= str(cut.date())}
    state["cost"] = {k: v for k, v in state.get("cost", {}).items() if k >= str(cut.date())}
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1)

    if new:
        title = "Lineup watchdog: %s" % (new[0][:90] if len(new) == 1 else "%d problems" % len(new))
        body = "Found at %s.\n\n%s\n\nThis issue was opened by the lineup watchdog (lineups/watchdog.py). Close it once it is sorted out.\n" % (
            t_et(now), "\n".join("- " + m for m in new))
        write_issue(title, body)
    else:
        print("All good: %d games checked, no new problems." % len(report))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
