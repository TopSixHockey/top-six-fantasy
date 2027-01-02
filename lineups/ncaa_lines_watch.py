#!/usr/bin/env python3
"""NCAA lines watcher - DRY RUN ONLY (it never edits index.html).

For each team in lineups/ncaa_x_accounts.json it:
  1. reads the team's recent X posts that have a photo (X API, app-only Bearer token),
  2. asks Claude to read the photo as a lineup graphic,
  3. checks the result (4 lines of 3 forwards, 3 pairs of defence, goalies, no duplicate numbers),
  4. compares it with the lines that are currently in index.html and reports the differences.

Secrets (GitHub Actions): X_BEARER_TOKEN, ANTHROPIC_API_KEY. Neither is ever printed.
Output: a console log, the GitHub job summary, and lineups/_watch_report.json.
"""
import argparse, base64, datetime, json, os, re, sys, unicodedata, urllib.error, urllib.parse, urllib.request
from itertools import zip_longest
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODEL = os.environ.get("LINES_MODEL", "claude-sonnet-5-5")
CHECK_MODEL = os.environ.get("CHECK_MODEL", "claude-opus-5-5")   # second, independent reading of every lineup put on the site
SCREEN_MODEL = os.environ.get("SCREEN_MODEL", "claude-haiku-5-5")   # cheap first look at a small copy of each photo; "off" turns it off
ET = ZoneInfo("America/New_York")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
# Words that teams use in their lineup posts. Only matching posts are fetched, so X bills only for those.
DEFAULT_EXTRA = ""   # no keyword filter: some teams post their lines with no "lines/lineup" wording (Minnesota, Notre Dame, Chicago...); Claude decides which photo is a lineup

PROMPT = """You are reading a college hockey team's game-day lineup graphic posted on X by @@HANDLE@@ (post text: "@@TEXT@@").
Decide whether the image is a lineup (forward lines, defence pairs, goalies) for an upcoming or current game. Season previews, final scores, stat graphics, schedules, promos and ordinary photos are NOT lineups.
Return ONLY a JSON object, with no other text, in this shape:
{"is_lineup": true or false,
 "what": "a few words saying what the image is, e.g. lineup, final score graphic, promo, photo",
 "opponent": "school name as shown, or null",
 "home_away": "vs" or "at" or null,
 "game_date": "YYYY-MM-DD" or null,
 "F": up to 4 forward lines, each a list of 3 players in the order shown, each player [number, "First Last"],
 "D": defence pairs, each a list of 2 players; a lone 7th defenceman goes last as a one-player list,
 "G": goalies in the order shown (starter first), each [number, "First Last"],
 "S": extras, scratches or non-dressing players if the graphic lists them (otherwise []), each [number, "First Last"],
 "C": captain's jersey number or null,
 "A": list of assistant captain jersey numbers,
 "uncertain": ["short note for anything hard to read"]}
A graphic that shows only the starting six (3 forwards, 2 defence, 1 goalie) is NOT a lineup: set is_lineup to false.
A game-notes sheet for the game that lists the forwards in rows of three (often with player bios and no LW/C/RW labels), the defencemen in pairs and the goalies IS a lineup: read each row of three forwards as a line, in order, and each row of two defencemen as a pair.
Rules: copy jersey numbers and name spellings exactly as shown. Never guess: if a number or name is unreadable use null for it and say so in "uncertain". Do not invent players. If the graphic shows a 13th forward, put him in "S". Use null for home_away when unclear ("vs" means home, "at" means away). If is_lineup is false, the other fields may be null."""


def http(url, headers=None, data=None, timeout=60):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read(), r.headers
    except urllib.error.HTTPError as e:
        raise RuntimeError("HTTP %s from %s: %s" % (e.code, url.split("?")[0], e.read()[:300].decode("utf-8", "replace")))


# ---------- X ----------
def xget(path, params):
    tok = os.environ["X_BEARER_TOKEN"]
    body, _ = http("https://api.x.com/2" + path + "?" + urllib.parse.urlencode(params), {"Authorization": "Bearer " + tok, "User-Agent": "TopSixLinesWatcher"})
    return json.loads(body)


def recent_photo_posts(handle, since, extra="", limit=20, replies=False, since_id=None):
    """Posts by the account that have an attachment, newest first. Uses recent search, so X bills only for the posts returned."""
    q = ("from:%s has:media -is:retweet%s %s" % (handle, "" if replies else " -is:reply", extra)).strip()  # some teams post their lines as a reply in a game-day thread
    base = {"query": q, "max_results": max(10, min(limit, 100)), "tweet.fields": "created_at", "expansions": "attachments.media_keys", "media.fields": "type,url,preview_image_url"}
    try:
        d = xget("/tweets/search/recent", dict(base, **({"since_id": since_id} if since_id else {"start_time": since.strftime("%Y-%m-%dT%H:%M:%SZ")})))
    except Exception as e:
        # recent search only goes back 7 days: a saved position older than that (a team with no posts for a week, e.g. the NTDP over
        # the holidays) is refused with HTTP 400 on every run, so fall back to the time window instead
        if not since_id or "since_id" not in str(e):
            raise
        d = xget("/tweets/search/recent", dict(base, start_time=since.strftime("%Y-%m-%dT%H:%M:%SZ")))
    media = {m["media_key"]: m for m in d.get("includes", {}).get("media", [])}
    out, withmedia = [], 0
    for t in d.get("data", []):
        keys = t.get("attachments", {}).get("media_keys", [])
        withmedia += 1 if keys else 0
        imgs = [media[k]["url"] for k in keys if k in media and media[k].get("type") == "photo" and media[k].get("url")]
        if not imgs:  # no photo: try the still frame (poster image) of a video or GIF; the video itself is never downloaded or watched
            imgs = [media[k]["preview_image_url"] for k in keys if k in media and media[k].get("type") in ("video", "animated_gif") and media[k].get("preview_image_url")]
        if imgs:
            out.append({"id": t["id"], "created": t["created_at"], "text": t.get("text", ""), "images": imgs})
    return out, {"posts": len(d.get("data", [])), "with_media": withmedia, "media": len(media), "types": sorted({str(m.get("type")) for m in media.values()}), "newest_id": (d.get("meta") or {}).get("newest_id")}  # newest first


# ---------- Claude ----------
def fetch_image(url, sizes=("large", "medium")):
    for size in sizes:
        body, hdr = http(url + ("&" if "?" in url else "?") + "name=" + size, {"User-Agent": UA})
        if len(body) < 4900000:
            break
    ct = (hdr.get("Content-Type") or "image/jpeg").split(";")[0].strip()
    return body, ct if ct in ("image/jpeg", "image/png", "image/webp", "image/gif") else "image/jpeg"


SCREEN_PROMPT = """This photo was posted on X by a hockey team's account @@HANDLE@@ (post text: "@@TEXT@@").
Is it a game-day LINEUP graphic: a list of the forward lines, defence pairs and goalies dressing for a game (numbers and/or names laid out by line)?
Final scores, stat graphics, schedules, promos, starting-six-only graphics, player photos and action shots are NOT lineups.
If you are not sure, or the text is too small to tell, answer "maybe".
Return ONLY a JSON object: {"lineup": "yes" or "no" or "maybe", "what": "a few words saying what the image is"}"""


def screen_image(url, handle, text):
    """Cheap first look (SCREEN_MODEL, small copy of the photo): ("no", what) when it is clearly not a lineup, otherwise ("yes"/"maybe", what).
    Any problem counts as "maybe", so the full reading still happens. -> (answer, what, usage)"""
    try:
        img, mt = fetch_image(url, ("small", "medium"))
        prompt = SCREEN_PROMPT.replace("@@HANDLE@@", handle).replace("@@TEXT@@", re.sub(r"\s+", " ", text)[:200].replace('"', "'"))
        payload = {"model": SCREEN_MODEL, "max_tokens": 100, "messages": [{"role": "user", "content": [
            {"type": "image", "source": {"type": "base64", "media_type": mt, "data": base64.b64encode(img).decode()}},
            {"type": "text", "text": prompt}]}]}
        body, _ = http("https://api.anthropic.com/v1/messages", {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"},
                       json.dumps(payload).encode(), 60)
        r = json.loads(body)
        txt = "".join(b.get("text", "") for b in r.get("content", []) if b.get("type") == "text")
        m = re.search(r"\{.*\}", txt, re.S)
        d = json.loads(m.group(0)) if m else {}
        ans = str(d.get("lineup", "maybe")).strip().lower()
        return (ans if ans in ("yes", "no") else "maybe"), d.get("what"), r.get("usage", {})
    except Exception as e:
        print("SCREEN ERROR %s | %s" % (handle, str(e)[:200]))
        return "maybe", None, {}


def read_lineup(img, media_type, handle, text, key="", model=None):
    prompt = PROMPT.replace("@@HANDLE@@", handle).replace("@@TEXT@@", re.sub(r"\s+", " ", text)[:200].replace('"', "'"))
    if key.startswith("ushl_"):
        prompt = prompt.replace("a college hockey team's", "a junior (USHL) hockey team's").replace('If the graphic shows a 13th forward, put him in "S".',
            'If the graphic shows a 13th forward (a card may call him the "extra skater"), add him as a fifth forward line with one player. List every defenceman shown as pairs of 2 in the order shown, with an odd one out as a one-player list at the end. Also add "ntdp_team": "U17" or "U18" if the graphic says Under-17/U17 or Under-18/U18, otherwise null.')
    if key.startswith("pwhl_"):
        prompt = prompt.replace("a college hockey team's", "a professional women's (PWHL) hockey team's").replace('If the graphic shows a 13th forward, put him in "S".',
            'Teams often call it a "projected lineup" or "PL". If the graphic shows a 13th forward, add her as a fifth forward line with one player. List every defender shown as pairs of 2 in the order shown, with an odd one out as a one-player list at the end.')
    if not key.startswith(("ushl_", "pwhl_")):  # NCAA: teams can dress 3 goalies, a 13th forward and 7-9 defencemen, all of which the site shows
        prompt = prompt.replace('"F": up to 4 forward lines, each a list of 3 players in the order shown, each player [number, "First Last"],',
            '"F": forward lines in the order shown, each a list of 3 players, each player [number, "First Last"]; if the graphic shows a 13th forward, add him as a fifth line that is a list with that one player,')
        prompt = prompt.replace('"D": defence pairs, each a list of 2 players; a lone 7th defenceman goes last as a one-player list,',
            '"D": every defenceman dressed (7, 8 or 9 is normal), as pairs of 2 in the order shown; an odd one out goes last as a one-player list,')
        prompt = prompt.replace('"G": goalies in the order shown (starter first), each [number, "First Last"],',
            '"G": every goalie the graphic shows as dressed for the game, in the order shown (starter first; dressing 3 goalies is normal), each [number, "First Last"]; a goalie the graphic lists as a scratch or non-dressing player goes in S instead,')
        prompt = prompt.replace('If the graphic shows a 13th forward, put him in "S".',
            'Never drop a dressed player: include a 13th forward, every defenceman and every goalie that the graphic shows as dressed. A player in a box or section labelled "Extra defenseman", "Extra D", "7th D" or similar is dressed: add him to D as the last, one-player row. A player labelled "Extra forward", "13th forward" or "Extra skater" is dressed: add him as the one-player fifth forward line (never put him in S). A skater listed under the forwards beyond the lines of three (for example one extra name after the last line) is that 13th forward, never a defenceman: defence pairs come only from the defence section.')
    payload = {"model": model or MODEL, "max_tokens": 2500, "messages": [{"role": "user", "content": [
        {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": base64.b64encode(img).decode()}},
        {"type": "text", "text": prompt}]}]}
    body, _ = http("https://api.anthropic.com/v1/messages", {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"},
                   json.dumps(payload).encode(), 180)
    r = json.loads(body)
    txt = "".join(b.get("text", "") for b in r.get("content", []) if b.get("type") == "text")
    m = re.search(r"\{.*\}", txt, re.S)
    return (json.loads(m.group(0)) if m else None), r.get("usage", {})


# ---------- what index.html has now ----------
def field(block, name):
    m = re.search(r"\n\s+" + name + r": ", block)
    if not m:
        return None
    rest = block[m.end():]
    n = re.search(r",?\s+[A-Za-z]+: ", rest)
    return json.loads((rest[:n.start()] if n else rest).strip().rstrip(","))


def _load_current(html, key):
    if key.startswith(("ushl_", "pwhl_")):
        var = "var %s_DATA = " % key[:4].upper()
        i = html.find(var)
        if i < 0:
            return None
        line = html[i + len(var):html.index("\n", i)].rstrip().rstrip(";")
        t = json.loads(line).get(key)
        if not t:
            return None
        return {"F": [[q for q in g if isinstance(q, list)] for g in t["F"]], "D": t["D"], "G": t["G"], "S": t["S"], "game": t.get("game", ""),
                "roster": {int(n) for n in t["p"] if str(n).isdigit()}, "fmt": key[:4], "note": t.get("note", "")}
    i = html.find("var NCHC_DATA = ")
    if i >= 0:
        line = html[i + len("var NCHC_DATA = "):html.index("\n", i)].rstrip().rstrip(";")
        for t in json.loads(line).values():
            if t.get("k") == key:
                return {"F": t["F"], "D": t["D"], "G": t["G"], "S": t["S"], "game": t.get("game", ""), "roster": {int(r[0]) for r in t["p"]}, "fmt": "nchc", "note": t.get("note", "")}
    mj = re.search(r'var K = "' + key + r'";\s*\n\s*L\[K\] = (\{.*\});\n[^\n]*\n([^\n]*)\n', html)
    if mj:
        o = json.loads(mj.group(1))
        return {"F": o["F"], "D": o["D"], "G": o["G"], "S": o.get("S") or [], "game": o.get("game", ""), "roster": {int(x) for x in re.findall(r'\[(\d+),"[A-Z]{1,2}"', mj.group(2))}, "fmt": "b", "note": o.get("note", "")}
    m = re.search(r"\n  L\." + key + r" = \{(.*?)\n  \};", html, re.S)
    if not m:
        return None
    b = m.group(1)
    g = re.search(r'game: "(.*?)", updated', b)
    roster = set()
    for pm in re.finditer(r'put\("' + key + r'", \[(.*?)\n  \]\);', html, re.S):
        roster |= {int(x) for x in re.findall(r'\[(\d+),"[A-Z]{1,2}"', pm.group(1))}
    return {"F": field(b, "F"), "D": field(b, "D"), "G": field(b, "G"), "S": field(b, "S") or [], "game": g.group(1) if g else "", "roster": roster, "fmt": "a"}


def load_current(html, key):
    cur = _load_current(html, key)
    if cur:  # a 13th forward is stored on a fifth line as [None, player, None]; keep only the players
        cur["F"] = [[q for q in g if isinstance(q, list)] for g in cur["F"]]
    return cur


def nums(groups):
    return [[p[0] for p in g if isinstance(p, list)] for g in groups]


def flat(lu):
    """every player [number, name] in a lineup (F and D are lists of groups; G and S are flat lists)"""
    return [p for grp in (lu.get("F") or []) + (lu.get("D") or []) for p in grp] + list(lu.get("G") or []) + list(lu.get("S") or [])


def _nz(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z ]", "", s.lower().replace(".", "")).strip()


USHL_FEED = "https://lscluster.hockeytech.com/feed/index.php?feed=modulekit&key=e828f89b243dc43f&client_code=ushl&lang=en&fmt=json&"
PWHL_FEED = "https://lscluster.hockeytech.com/feed/index.php?feed=modulekit&key=446521baf8c38984&client_code=pwhl&lang=en&fmt=json&"
_USHL_ROSTERS = {}


def ushl_roster(key):
    """[(number, first, last)] for a USHL or PWHL team from the league's own roster feed (the roster the team websites show)."""
    if key in _USHL_ROSTERS:
        return _USHL_ROSTERS[key]
    out = []
    try:
        def get(q):
            req = urllib.request.Request((PWHL_FEED if key.startswith("pwhl_") else USHL_FEED) + q, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                t = r.read().decode("utf-8", "replace").strip()
            return json.loads(t[1:-1] if t.startswith("(") else t)["SiteKit"]
        sid = next(x["season_id"] for x in get("view=seasons")["Seasons"]
                   if str(x.get("career")) == "1" and str(x.get("playoff")) == "0" and "pre" not in str(x.get("season_name", "")).lower())
        slug = key[5:]
        slug = "usahockeyntdp" if "ntdp" in slug else slug
        team = next((t for t in get("view=teamsbyseason&season_id=%s" % sid)["Teamsbyseason"]
                     if _nz(t.get("name")).replace(" ", "").startswith(slug)), None)
        if team:
            def walk(o):
                if isinstance(o, list):
                    for x in o:
                        walk(x)
                elif isinstance(o, dict):
                    if "tp_jersey_number" in o:
                        if str(o.get("tp_jersey_number", "")).isdigit():
                            out.append((int(o["tp_jersey_number"]), o.get("first_name", ""), o.get("last_name", "")))
                    else:
                        for v in o.values():
                            walk(v)
            walk(get("view=roster&season_id=%s&team_id=%s" % (sid, team["id"]))["Roster"])
    except Exception as e:
        print("USHL roster lookup failed for", key, str(e)[:80])
    _USHL_ROSTERS[key] = out
    return out


def fill_scratch_numbers(lu, key):
    """A scratch listed without a number: take it from the team's roster (USHL league feed); if it is not there either, #0."""
    for q in lu.get("S") or []:
        if not (isinstance(q, list) and len(q) > 1) or isinstance(q[0], int):
            continue
        nm = _nz(q[1])
        ros = ushl_roster(key) if key.startswith(("ushl_", "pwhl_")) else []
        hit = [n for n, f, l in ros if _nz("%s %s" % (f, l)) == nm]
        if not hit and nm:
            last = nm.split(" ")[-1]
            hit = [n for n, f, l in ros if _nz(l) == last]
            if len(hit) > 1 and " " in nm:
                hit = [n for n, f, l in ros if _nz(l) == last and _nz(f).startswith(nm.split(" ")[0])]
        q[0] = hit[0] if len(hit) == 1 else 0


# ---------- writing lines into index.html (used only with --apply) ----------
def fmt_date(d):
    return d.strftime("%b ") + str(d.day) + d.strftime(", %Y")


def parse_game_date(game):
    m = re.search(r"\u00b7 (\w+ \d+, \d{4})", game or "")
    try:
        return datetime.datetime.strptime(m.group(1), "%b %d, %Y").date() if m else None
    except ValueError:
        return None


def js(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def names_of(cur):
    m = {}
    for grp in cur["F"] + cur["D"]:
        for q in grp:
            m[q[0]] = [q[1], q[2]]
    for q in cur["G"] + cur["S"]:
        m[q[0]] = [q[1], q[2]]
    return m


def build_lines(lu, cur, ros=None):
    """New F, D, G, S in the site's shape [number, first, last]. Names already on the site are kept as they are spelled there;
    a new player's full name comes from the league roster (ros: [(number, first, last)]) when the number is on it."""
    nm, flagged = names_of(cur), []
    rn = {n: (f, l) for n, f, l in (ros or [])}

    def pl(q):
        n, full = q[0], str(q[1] or "")
        if n in nm:
            return [n, nm[n][0], nm[n][1]]
        if n in rn and _nz(full).split()[-1:] == _nz(rn[n][1]).split()[-1:]:
            return [n, rn[n][0], rn[n][1]]
        parts = full.split(" ", 1)
        flagged.append("%s %s" % (n, full))
        return [n, parts[0], parts[1] if len(parts) > 1 else ""]

    F, D = [[pl(q) for q in g] for g in lu["F"]], [[pl(q) for q in g] for g in lu["D"]]
    G = [pl(q) for q in lu["G"]]
    dressed = {q[0] for g in F + D for q in g} | {q[0] for q in G}
    S = [pl(q) for q in lu.get("S") or []]
    seen = {q[0] for q in S} | dressed
    old = [q for g in cur["F"] + cur["D"] for q in g] + cur["G"] + cur["S"]
    S += [[q[0], q[1], q[2]] for q in old if q[0] not in seen]  # keep players the site already lists as scratches (or dressed last time)
    return F, D, G, sorted(S, key=lambda q: q[0]), flagged


def tline(g):
    return ", ".join("%s %s" % (q[0], q[2] or q[1]) for q in g if isinstance(q, list))


def diffs(old, new, label):
    out = []
    for i, (o, n) in enumerate(zip_longest(old, new)):
        if [q[0] for q in o or [] if isinstance(q, list)] != [q[0] for q in n or [] if isinstance(q, list)]:
            out.append("- %s %d: %s -> %s" % (label, i + 1, tline(o) if o else "(none)", tline(n) if n else "(none)"))
    return out


def write_team(html, key, fmt, F, D, G, S, game, updated, note, cap):
    if fmt in ("ushl", "pwhl"):
        var = "var %s_DATA = " % fmt.upper()
        i = html.index(var) + len(var)
        j = html.index("\n", i)
        line = html[i:j]
        data = json.loads(line.rstrip().rstrip(";"))
        if js(data) + ";" != line.rstrip():
            raise ValueError("%s data is not in the compact form I expect" % fmt.upper())
        pad = lambda g: g if len(g) == 3 else (["h", g[0], g[1], "h"] if len(g) == 2 else [None, g[0], None])
        t = data[key]
        t.update({"F": [pad(g) for g in F], "D": D, "G": G, "S": S, "game": game})
        if cap:  # captains also come from Elite Prospects, so add the graphic's C/A to the ones already on the site
            c = dict(t.get("cap") or {})
            c.update(cap)
            t["cap"] = c
        return html[:i] + js(data) + ";" + line[len(line.rstrip()):] + html[j:]
    F = [["h", g[0], g[1], "h"] if len(g) == 2 else g for g in F]   # a line of two (11 forwards) sits centred, as on the site's other pages
    if fmt == "nchc":
        i = html.index("var NCHC_DATA = ") + len("var NCHC_DATA = ")
        j = html.index("\n", i)
        line = html[i:j]
        data = json.loads(line.rstrip().rstrip(";"))
        if js(data) + ";" != line.rstrip():
            raise ValueError("NCHC data is not in the compact form I expect")
        for t in data.values():
            if t.get("k") == key:
                t.update({"F": F, "D": D, "G": G, "S": S, "game": game, "note": note})
                t.pop("score", None)
                if cap:
                    t["cap"] = cap
                break
        else:
            raise ValueError("team not in NCHC data")
        return html[:i] + js(data) + ";" + html[j:]
    if fmt == "b":
        m = re.search(r'(var K = "' + key + r'";\s*\n\s*L\[K\] = )(\{.*\})(;\n)', html)
        o = json.loads(m.group(2))
        if js(o) != m.group(2) or not set(o) <= {"game", "updated", "note", "F", "D", "G", "S", "score"}:
            raise ValueError("lines block is not in the form I expect")
        o.update({"F": F, "D": D, "G": G, "S": S, "game": game, "updated": updated, "note": note})
        o.pop("score", None)
        return html[:m.start(2)] + js(o) + html[m.end(2):]
    m = re.search(r"\n  L\." + key + r" = \{(.*?)\n  \};", html, re.S)
    if not m or not set(re.findall(r"(?:^|\n)    ([A-Za-z]+): ", m.group(1))) <= {"game", "updated", "note", "F", "D", "G", "S"}:
        raise ValueError("lines block is not in the form I expect")
    rows = ",\n".join("      " + js(g) for g in F)
    blk = '\n    game: %s, updated: %s,\n    note: %s,\n    F: [\n%s\n    ],\n    D: %s,\n    G: %s,\n    S: %s' % (
        json.dumps(game, ensure_ascii=False), json.dumps(updated, ensure_ascii=False), json.dumps(note, ensure_ascii=False), rows, js(D), js(G), js(S))
    return html[:m.start(1)] + blk + html[m.end(1):]


def second_read(c, key):
    """A second, independent reading of the same graphic by a stronger model (CHECK_MODEL). The lineup has already gone on the
    site; any disagreement is printed as SECOND READ MISMATCH for the watchdog to e-mail. -> (input tokens, output tokens)"""
    try:
        img, mt = (c["img"], c["mt"]) if c.get("img") else fetch_image(c["url"])
        lu2, use = read_lineup(img, mt, "@" + c["handle"], c["text"], key, model=CHECK_MODEL)
    except Exception as e:
        print("SECOND READ ERROR %s | %s" % (key, str(e)[:200]))
        return 0, 0
    tin, tout = use.get("input_tokens", 0), use.get("output_tokens", 0)
    if not (lu2 and lu2.get("is_lineup")):
        print("SECOND READ MISMATCH %s | the second reading did not see a lineup in this graphic | %s" % (key, c["row"].get("post", "")))
        return tin, tout
    try:
        fill_numbers(lu2, c["cur"])
        normalize(lu2, key)
        fill_scratch_numbers(lu2, key)
        for grp in (lu2.get("F") or []) + (lu2.get("D") or []):
            grp[:] = [q for q in grp if not (isinstance(q, list) and q and q[0] is None and not (q[1:] and q[1]))]
        dn2 = {q[0] for grp in (lu2.get("F") or []) + (lu2.get("D") or []) for q in grp if isinstance(q, list) and q} | {q[0] for q in (lu2.get("G") or []) if isinstance(q, list) and q}
        lu2["S"] = [q for q in (lu2.get("S") or []) if not (isinstance(q, list) and q and q[0] in dn2 and q[0] not in (0, None))]   # same rule as the first reading: a dressed player (e.g. an "extra skater") is not also a scratch
    except Exception:
        pass
    a = c["lu"]

    def lines(lu, k):   # each line or pair as a sorted list of numbers, in order
        return [sorted(str(q[0]) for q in g if isinstance(q, list) and q) for g in (lu.get(k) or [])]

    def dressed(lu):
        return {str(q[0]) for g in (lu.get("F") or []) + (lu.get("D") or []) for q in g if isinstance(q, list) and q} | \
               {str(q[0]) for q in (lu.get("G") or []) if isinstance(q, list) and q}

    diffs = []
    if lines(a, "F") != lines(lu2, "F"):
        diffs.append("forward lines")
    if lines(a, "D") != lines(lu2, "D"):
        diffs.append("defence pairs")
    if [str(q[0]) for q in (a.get("G") or [])] != [str(q[0]) for q in (lu2.get("G") or [])]:
        diffs.append("goalies")
    if {str(q[0]) for q in (a.get("S") or []) if q} != {str(q[0]) for q in (lu2.get("S") or []) if q}:
        diffs.append("scratches")
    only1, only2 = sorted(dressed(a) - dressed(lu2)), sorted(dressed(lu2) - dressed(a))
    if only1 or only2:
        diffs.append("dressed only in the first reading: %s; only in the second: %s" % (", ".join("#" + n for n in only1) or "none",
                                                                                       ", ".join("#" + n for n in only2) or "none"))
    if diffs:
        print("SECOND READ MISMATCH %s | %s | %s" % (key, "; ".join(diffs), c["row"].get("post", "")))
    else:
        print("SECOND READ OK %s" % key)
    return tin, tout


def pwhl_opponent(key, day):
    """(home_away, opponent's full name) for a PWHL team's game that day from the league's scorebar (graphics often name only the nickname)."""
    try:
        url = ("https://lscluster.hockeytech.com/feed/index.php?feed=modulekit&view=scorebar&numberofdaysahead=2&numberofdaysback=14"
               "&key=%s&client_code=pwhl&lang=en&fmt=json" % PWHL_KEY)
        body, _ = http(url, {"User-Agent": "TopSixHockey-lineup-bot"}, timeout=30)
        d = json.loads(body)
        games = (d.get("SiteKit") or d).get("Scorebar") or []
        for dd in (day, day + datetime.timedelta(days=1)):   # a projected lineup can be posted the evening before
            for g in games:
                if g.get("Date") != dd.isoformat():
                    continue
                h, v = _plain(g.get("HomeLongName")), _plain(g.get("VisitorLongName"))
                for f in PWHL_NAMES.get(key, []):
                    if f in h:
                        return "vs", g.get("VisitorLongName")
                    if f in v:
                        return "at", g.get("HomeLongName")
    except Exception as e:
        print("PWHL schedule lookup failed for", key, str(e)[:80])
    return None


def schedule_opponent(html, key, day):
    """(home_away, opponent) for an NCAA team's game that day from NCAA.com's scoreboard, for graphics that do not name the opponent."""
    if key.startswith("pwhl_"):
        return pwhl_opponent(key, day)
    if not key.startswith("ncaa_"):
        return None
    m = re.search(r"var NCSEO = \{([^}]*)\}", html)
    slug = dict(re.findall(r'(ncaa_[a-z0-9]+): "([^"]+)"', m.group(1))).get(key) if m else None
    if not slug:
        return None
    try:
        import ncaa_live
        for c in ncaa_live.fetch_day(day, day.year if day.month >= 8 else day.year - 1):
            ts = c.get("teams") or []
            me = [t for t in ts if ncaa_live.canon(t) == slug]
            if me and len(ts) == 2:
                opp = [t for t in ts if t is not me[0]][0]
                return ("vs" if me[0].get("isHome") else "at"), opp.get("nameShort") or opp.get("nameFull")
    except Exception as e:
        print("schedule lookup failed for", key, str(e)[:80])
    return None


CONFIRM = {}   # post url + new numbers -> result of the second reading (kept in the watch state, so a post is not read again every run)


def confirm_new(c, key, new):
    """New jersey numbers (a call-up, a new backup goalie, a trade) go on the site only when a second, independent reading by the
    stronger model (CHECK_MODEL) sees each of them with the same last name. -> None when confirmed, otherwise the reason."""
    ck = "%s|%s" % (c.get("url"), ",".join(map(str, sorted(new, key=str))))
    if ck in CONFIRM:
        return CONFIRM[ck] or None
    try:
        img, mt = (c["img"], c["mt"]) if c.get("img") else fetch_image(c["url"])
        lu2, _ = read_lineup(img, mt, "@" + c["handle"], c["text"], key, model=CHECK_MODEL)
    except Exception as e:
        return "second reading failed: %s" % str(e)[:80]   # not kept: try again next run
    if not (lu2 and lu2.get("is_lineup")):
        why = "the second reading saw no lineup"
    else:
        def names(lu):
            out = {}
            for q in flat(lu):
                if isinstance(q, list) and len(q) > 1 and q[0] is not None and q[1]:
                    out.setdefault(str(q[0]), _nz(q[1]).split()[-1:])
            return out
        a, b = names(c["lu"]), names(lu2)
        bad = [n for n in new if not a.get(str(n)) or a.get(str(n)) != b.get(str(n))]
        why = ("the second reading disagrees on %s" % bad) if bad else ""
    CONFIRM[ck] = why
    return why or None


def apply_changes(html, cands, today):
    """Returns (new html, report text). Only teams whose lineup passed every check are written."""
    done, skipped, body = [], [], []
    for key, c in cands.items():
        lu, cur, pdt, row = c["lu"], c["cur"], c["date"], c["row"]
        try:
            if row.get("new_numbers"):   # a player new to the site: only with a second reading that agrees on his number and name
                why = confirm_new(c, key, row["new_numbers"])
                if why:
                    raise ValueError("numbers not on the site roster: %s (%s)" % (row["new_numbers"], why))
                print("new numbers %s confirmed by a second reading: %s" % (row["new_numbers"], key))
            if key.startswith("pwhl_") or not lu.get("opponent") or lu.get("home_away") not in ("vs", "at"):
                got = schedule_opponent(html, key, pdt)   # PWHL: always the schedule's full team name; some graphics (e.g. Union's) do not name the opponent
                if got:
                    lu["home_away"], lu["opponent"] = got
            if not lu.get("opponent") or lu.get("home_away") not in ("vs", "at"):
                raise ValueError("opponent or home/away not readable")
            cd = parse_game_date(cur["game"])
            if cd and pdt < cd:
                raise ValueError("the post is older than the lines on the site")
            F, D, G, S, flagged = build_lines(lu, cur, ushl_roster(key) if key.startswith(("ushl_", "pwhl_")) else None)
            F = [[None, g[0], None] if len(g) == 1 else g for g in F]   # a lone 13th forward sits in the centre of a fifth line
            game = "Last game: <b>%s %s</b> \u00b7 %s" % (lu["home_away"], lu["opponent"], fmt_date(pdt))
            note = "Lines are from the team's lineup post on X for the %s game %s %s." % (fmt_date(pdt)[:-6], lu["home_away"], lu["opponent"])
            if c.get("src"):   # read from the team's backup account
                note = "Lines are from @%s's lineup post on X for the %s game %s %s (not the team's own account)." % (c["src"], fmt_date(pdt)[:-6], lu["home_away"], lu["opponent"])
            cap = {}
            if lu.get("C") is not None:
                cap[str(lu["C"])] = "C"
            for q in lu.get("A") or []:
                cap[str(q)] = "A"
            new_html = write_team(html, key, cur["fmt"], F, D, G, S, game, fmt_date(today), note, cap)
            chk = load_current(new_html, key)
            if nums(chk["F"]) != nums(F) or nums(chk["D"]) != nums(D) or [q[0] for q in chk["G"]] != [q[0] for q in G] or [q[0] for q in chk["S"]] != [q[0] for q in S]:
                raise ValueError("re-reading the written lines did not give the same lines")
            if abs(len(new_html) - len(html)) > 0.01 * len(html):
                raise ValueError("the file changed size more than expected")
            html = new_html
            lines = ["### %s: %s %s, %s" % (key.replace("ncaa_", ""), lu["home_away"], lu["opponent"], fmt_date(pdt)), "Source: %s" % row["post"]]
            lines += diffs(cur["F"], F, "Forwards line") + diffs(cur["D"], D, "Defence pair") + diffs([cur["G"]], [G], "Goalies") + diffs([cur["S"]], [S], "Scratches")
            if flagged:
                lines.append("- Names not already on the site (split from the graphic, please check): " + ", ".join(flagged))
            body.append("\n".join(lines))
            done.append(key)
        except Exception as e:
            skipped.append("- %s: %s" % (key, e))
    text = "Lines read from each team's own lineup post on X by Claude. Merging this updates the site, and the NCAA X poster then posts each changed team.\n\n" + "\n\n".join(body)
    if skipped:
        text += "\n\n### Not changed\n" + "\n".join(skipped)
    return html, done, text


def normalize(lu, key=""):
    """Site convention: NCAA teams may dress 3 goalies, all shown in G. USHL keeps two goalies in G and lists any extra goalie with the scratches."""
    G = list(lu.get("G") or [])
    if len(G) > 2 and key.startswith(("ushl_", "pwhl_")):
        lu["S"] = sorted(list(lu.get("S") or []) + G[2:], key=lambda q: q[0] if isinstance(q[0], int) else 999)
        lu["G"] = G[:2]
    return lu


def check(lu, key=""):
    bad = []
    try:
        F, D, G = lu.get("F") or [], lu.get("D") or [], lu.get("G") or []
        if key.startswith(("ushl_", "pwhl_")):  # USHL / PWHL teams often dress a 13th forward and 7-9 defencemen
            if not 4 <= len(F) <= 6 or any(len(x) != 3 for x in F[:3]) or len(F[3]) not in (2, 3) or any(len(x) != 1 for x in F[4:]):
                bad.append("forwards are not 4 lines (plus optional extra forwards)")
            if not 3 <= len(D) <= 5 or any(len(x) != 2 for x in D[:-1]) or len(D[-1]) not in (1, 2):
                bad.append("defence is not 3-5 pairs")
        if not key.startswith(("ushl_", "pwhl_")) and (len(F) not in (4, 5) or any(len(x) != 3 for x in F[:3]) or len(F[3]) not in (2, 3) or (len(F) == 5 and len(F[4]) != 1)):
            bad.append("forwards are not 4 lines of 3 (the 4th may have 2; + optional 13th forward)")   # 11 forwards: Michigan State, Dec 30, 2026 (7 players at the World Juniors)
        if not key.startswith(("ushl_", "pwhl_")) and (not 3 <= len(D) <= 5 or any(len(x) != 2 for x in D[:-1]) or len(D[-1]) not in (1, 2)):
            bad.append("defence is not 3-5 rows of pairs (the last row may be one player)")
        if not 1 <= len(G) <= 3:
            bad.append("%d goalies" % len(G))
        ns = [p[0] for p in flat(lu)]
        if any(not isinstance(n, int) for n in ns):
            bad.append("a jersey number is missing or unreadable")
        elif len(set(n for n in ns if n != 0)) != len([n for n in ns if n != 0]):   # several #0 scratches are fine
            bad.append("a jersey number appears twice")
    except (TypeError, IndexError, KeyError):
        bad.append("the result is not in the expected shape")
    return bad



def _last(p):
    """last name of a player entry: [number, first, last] (site) or [number, "First Last"] (as read)"""
    if not isinstance(p, list) or len(p) < 2:
        return ""
    if len(p) > 2 and isinstance(p[2], str) and p[2].strip():
        return _nz(p[2]).split(" ")[-1]
    return _nz(p[1]).split(" ")[-1] if isinstance(p[1], str) else ""


def other_team(lu, cur):
    """True when a lineup card is clearly another team's: a post can include the opponent's card next to the team's own
    (St. Lawrence posted Vermont's card with its own on Dec 10, 2026). A card is another team's when fewer than 30% of the
    last names on it are on this team's current lineup (dressed players and scratches). Any problem -> False (read as usual)."""
    try:
        mine = {_last(p) for p in flat(cur)} - {""}
        theirs = {_last(p) for p in flat(lu)} - {""}
        if len(mine) < 8 or len(theirs) < 8:
            return False
        return len(mine & theirs) < 0.3 * len(theirs)
    except Exception:
        return False


STATE = os.path.join(HERE, "watch_state.json")   # newest post already read per account (kept between runs by the workflow cache)
READS = os.path.join(HERE, "read_cache.json")   # what was read from each image (url|ncaa or url|ushl), so a graphic is sent to Claude only once


# ---------- game-day window (automatic runs only) ----------
# X bills for every post and image a search returns, so an account is only searched from 2 hours before its team's
# puck drop until its lineup for that game is on the site (or 2 hours after puck drop). Teams that cannot be matched to
# a schedule, or a schedule that cannot be read, fall back to the old behaviour: checked all day.
GAMEDAY = os.path.join(HERE, "gameday.json")   # today's puck-drop times, re-read at most once an hour (kept by the workflow cache)
BEFORE = datetime.timedelta(hours=float(os.environ.get("WINDOW_BEFORE_HOURS", "2")))
AFTER = datetime.timedelta(hours=float(os.environ.get("WINDOW_AFTER_HOURS", "2")))
LOOKBACK = datetime.timedelta(hours=8)   # first search of a game day looks back this far before puck drop (lineups posted early)
USHL_NAMES = {"ushl_cedarrapids": ["cedarrapids"], "ushl_chicago": ["chicago"], "ushl_desmoines": ["desmoines"], "ushl_dubuque": ["dubuque"],
              "ushl_fargo": ["fargo"], "ushl_greenbay": ["greenbay"], "ushl_lincoln": ["lincoln"], "ushl_madison": ["madison"],
              "ushl_muskegon": ["muskegon"], "ushl_omaha": ["omaha"], "ushl_siouxcity": ["siouxcity"], "ushl_siouxfalls": ["siouxfalls"],
              "ushl_tricity": ["tricity"], "ushl_waterloo": ["waterloo"], "ushl_youngstown": ["youngstown"],
              "ushl_usntdp17": ["ntdp", "teamusa", "usahockey"], "ushl_usntdp18": ["ntdp", "teamusa", "usahockey"]}
PWHL_NAMES = {"pwhl_boston": ["boston"], "pwhl_detroit": ["detroit"], "pwhl_hamilton": ["hamilton"], "pwhl_minnesota": ["minnesota"],
              "pwhl_montreal": ["montreal"], "pwhl_newyork": ["newyork"], "pwhl_ottawa": ["ottawa"], "pwhl_sanjose": ["sanjose"],
              "pwhl_seattle": ["seattle"], "pwhl_toronto": ["toronto"], "pwhl_vancouver": ["vancouver"], "pwhl_vegas": ["vegas"]}
PWHL_KEY = "446521baf8c38984"


# Atlantic Hockey teams are not in the page's NCSEO list yet; these are their NCAA.com names (as in ncaa_live.OURS)
ATLANTIC_SLUGS = {"ncaa_army": "army", "ncaa_bentley": "bentley", "ncaa_niagara": "niagara", "ncaa_robertmorris": "robert-morris",
                  "ncaa_sacredheart": "sacred-heart", "ncaa_airforce": "air-force", "ncaa_holycross": "holy-cross", "ncaa_canisius": "canisius",
                  # Independents (their NCSEO entries are also added after the NCSEO object on the page)
                  "ncaa_alaska": "alas-fairbanks", "ncaa_liu": "long-island", "ncaa_lindenwood": "lindenwood"}


def _plain(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    return re.sub(r"[^a-z]", "", "".join(c for c in s if not unicodedata.combining(c)).lower())


def _ncaa_games(html, keys, day):
    """{key: [puck drop epochs]} from NCAA.com's scoreboard, plus the keys that could not be matched. None if the scoreboard looks broken."""
    m = re.search(r"var NCSEO = \{([^}]*)\}", html)
    slugs = dict(re.findall(r'(ncaa_[a-z0-9]+): "([^"]+)"', m.group(1))) if m else {}
    for k, v in ATLANTIC_SLUGS.items():
        slugs.setdefault(k, v)
    import ncaa_live
    season = day.year if day.month >= 8 else day.year - 1
    contests = ncaa_live.fetch_day(day, season)
    if not contests:   # no games today, or the scoreboard stopped answering: a normal season has games within a week
        if not any(ncaa_live.fetch_day(day + datetime.timedelta(days=i), season) for i in range(1, 7)):
            return None
    out = {}
    for c in contests:
        st = str(c.get("startTimeEpoch") or "")
        if not st.isdigit():
            continue
        names = {ncaa_live.canon(t) for t in c.get("teams") or []}
        for k in keys:
            if slugs.get(k) in names:
                out.setdefault(k, []).append(int(st))
    return out, [k for k in keys if k not in slugs]


def _ushl_games(keys, day, client="ushl", apikey="e828f89b243dc43f", names=None):
    """{key: [puck drop epochs]} from the league's HockeyTech scorebar (USHL or PWHL), plus the keys that could not be matched."""
    names = USHL_NAMES if names is None else names
    url = ("https://lscluster.hockeytech.com/feed/index.php?feed=modulekit&view=scorebar&numberofdaysahead=1"
           "&numberofdaysback=1&key=%s&client_code=%s&lang=en&fmt=json" % (apikey, client))
    body, _ = http(url, {"User-Agent": "TopSixHockey-lineup-bot"}, timeout=30)
    d = json.loads(body)
    games = (d.get("SiteKit") or d).get("Scorebar")
    if games is None:
        raise RuntimeError("no Scorebar in the %s feed" % client.upper())
    out = {}
    for g in games:
        if g.get("Date") != day.isoformat():
            continue
        try:
            st = int(datetime.datetime.fromisoformat(g["GameDateISO8601"]).timestamp())
        except Exception:
            continue
        teams = [_plain(g.get("HomeLongName")), _plain(g.get("VisitorLongName"))]
        for k in keys:
            if any(f in t for f in names.get(k, []) for t in teams):
                out.setdefault(k, []).append(st)
    return out, [k for k in keys if k not in names]


def game_day_plan(html, keys, now):
    """{"games": {key: [puck drop epochs]}, "all_day": [keys checked all day]} for today (Eastern date). Never raises."""
    day = now.astimezone(ET).date()
    try:
        old = json.load(open(GAMEDAY))
        if old.get("date") == day.isoformat() and now.timestamp() - old.get("fetched", 0) < 3600 and set(keys) <= set(old.get("keys", [])):
            return old
    except Exception:
        pass
    plan = {"date": day.isoformat(), "fetched": now.timestamp(), "keys": sorted(keys), "games": {}, "all_day": []}
    nk, uk = [k for k in keys if k.startswith("ncaa_")], [k for k in keys if k.startswith("ushl_")]
    pk = [k for k in keys if k.startswith("pwhl_")]
    for lg, ks, fn in (("NCAA", nk, lambda: _ncaa_games(html, nk, day)), ("USHL", uk, lambda: _ushl_games(uk, day)),
                       ("PWHL", pk, lambda: _ushl_games(pk, day, "pwhl", PWHL_KEY, PWHL_NAMES))):
        if not ks:
            continue
        try:
            got = fn()
            if got is None:
                raise RuntimeError("no games found for the next 7 days")
            plan["games"].update(got[0])
            plan["all_day"] += got[1]
        except Exception as e:
            print("%s schedule could not be read (%s): checking every %s team all day" % (lg, str(e)[:100], lg))
            plan["all_day"] += ks
            plan["fetched"] = 0   # try the schedule again next run
    # The NTDP also plays college exhibitions (U18 vs Bowling Green on Dec 28, 2026) that are not on the USHL schedule, so the
    # schedule says "no game today" and their lineup post was never read: check them all day unless a USHL game is listed.
    plan["all_day"] += [k for k in keys if k.startswith("ushl_usntdp") and k not in plan["games"] and k not in plan["all_day"]]
    try:
        json.dump(plan, open(GAMEDAY, "w"))
    except Exception:
        pass
    return plan


def id_time(tweet_id):
    """When an X post was made, from its id (X ids carry their own timestamp)."""
    return datetime.datetime.fromtimestamp(((int(tweet_id) >> 22) + 1288834974657) / 1000, datetime.timezone.utc)


def rkey(url, key):
    """Read-cache key. The reading only depends on the league's prompt, so teams sharing an account (U17/U18 NTDP) or a backup account share it."""
    return "%s|%s" % (url, key[:4] if key.startswith(("ushl_", "pwhl_")) else "ncaa")


def save_reads(reads):
    try:
        json.dump(dict(list(reads.items())[-3000:]), open(READS, "w"))
    except Exception as e:
        print("could not save the read cache: %s" % str(e)[:200])


def skey(ck):
    return "%s|%s" % (ck[0], int(bool(ck[2])))


def fill_numbers(lu, cur):
    """Some teams post lines by name only (no jersey numbers). Fill the numbers in from the names already on the site."""
    def nz(s):
        s = unicodedata.normalize("NFKD", str(s or ""))
        s = "".join(c for c in s if not unicodedata.combining(c))
        return re.sub(r"[^a-z ]", "", s.lower().replace(".", "")).strip()
    names = names_of(cur)
    role = {}   # which part of the lineup the site had each player in (F, D or G), to tell two players with the same last name apart
    for sec in ("F", "D"):
        for grp in cur[sec]:
            for q in grp:
                role.setdefault(q[0], set()).add(sec)
    for q in cur["G"]:
        role.setdefault(q[0], set()).add("G")
    full, last = {}, {}
    for n, v in names.items():
        full.setdefault(nz("%s %s" % (v[0], v[1])), n)
        last.setdefault(nz(v[1]), []).append(n)

    def fix(q, sec=None, force=False):
        if isinstance(q, list) and len(q) > 1:
            nm = nz(q[1])
            n = full.get(nm)            # a name that is already on the site wins over a number read from the graphic
            if n is None and nm and (force or not isinstance(q[0], int)):   # force: the number read is shared with another player (a typo on the card)
                tok = nm.split(" ")[-1]
                cand = [x for k, ns in last.items() if k == tok or k.endswith(" " + tok) for x in ns]
                if len(cand) > 1 and " " in nm:   # two players with that last name: use the first name or initial ("G. Garry")
                    first = nm.split(" ")[0]
                    cand = [x for x in cand if nz(names[x][0]).startswith(first)]
                if len(cand) > 1 and sec:         # surname only and two players share it: pick the one the site had in this part of the lineup (Young on a forward line vs Young on defence)
                    same = [x for x in cand if sec in role.get(x, ())]
                    if len(same) == 1:
                        cand = same
                n = cand[0] if len(cand) == 1 else None
            if n is not None:
                q[0] = n
    for sec, groups in (("F", lu.get("F") or []), ("D", lu.get("D") or [])):
        for grp in groups:
            for q in grp:
                fix(q, sec)
    for q in lu.get("G") or []:
        fix(q, "G")
    for q in lu.get("S") or []:
        fix(q)
    # A number that appears twice is usually a typo on the graphic (Dartmouth's card, Dec 13, 2026, listed Silverberg as #7 like Nikora).
    # Look those players up on the roster by initial / last name; anything the roster cannot settle is still flagged for review by check().
    seen = {}
    for sec, groups in (("F", lu.get("F") or []), ("D", lu.get("D") or [])):
        for grp in groups:
            for q in grp:
                if isinstance(q, list) and q and isinstance(q[0], int) and q[0] != 0:
                    seen.setdefault(q[0], []).append((q, sec))
    for q in lu.get("G") or []:
        if isinstance(q, list) and q and isinstance(q[0], int) and q[0] != 0:
            seen.setdefault(q[0], []).append((q, "G"))
    for n0, qs in seen.items():
        if len(qs) > 1:
            for q, sec in qs:
                before = q[0]
                q[0] = None
                fix(q, sec, True)
                if q[0] is None:
                    q[0] = before


def pdate(created):
    return datetime.datetime.fromisoformat(created.replace("Z", "+00:00")).astimezone(ET).date()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=48)
    ap.add_argument("--teams", default="")
    ap.add_argument("--max-images", type=int, default=30, help="most photos to read per team")
    ap.add_argument("--extra", default="", help="extra X search terms, e.g. (lines OR lineup)")
    ap.add_argument("--limit", type=int, default=20, help="most posts to fetch per team")
    ap.add_argument("--apply", action="store_true", help="write the changed lines into index.html (the workflow then opens a pull request)")
    ap.add_argument("--use-state", action="store_true", help="only read posts newer than the last run (state kept in watch_state.json)")
    ap.add_argument("--explore", action="store_true", help="only list each team's recent media posts (no Claude)")
    ap.add_argument("--all-day", action="store_true", help="with --use-state: check every team, not only teams close to puck drop")
    a = ap.parse_args()
    acc = {k: v for k, v in json.load(open(os.path.join(HERE, "ncaa_x_accounts.json"))).items() if not k.startswith("_")}
    if os.path.exists(os.path.join(HERE, "ushl_x_accounts.json")):  # USHL teams (hidden preview on the site, never posted to X)
        acc.update({k: v for k, v in json.load(open(os.path.join(HERE, "ushl_x_accounts.json"))).items() if not k.startswith("_")})
    if os.path.exists(os.path.join(HERE, "pwhl_x_accounts.json")):  # PWHL teams (each team's own account)
        acc.update({k: v for k, v in json.load(open(os.path.join(HERE, "pwhl_x_accounts.json"))).items() if not k.startswith("_")})
    want = {x.strip() for x in a.teams.split(",") if x.strip()}
    if want:
        acc = {k: v for k, v in acc.items() if k in want}
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    state = {}
    if a.use_state and os.path.exists(STATE):
        try:
            state = json.load(open(STATE))
        except Exception:
            state = {}
    CONFIRM.update(state.get("confirm") or {})
    since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=a.hours)
    print("Looking back %g hours from %s UTC; model %s\n" % (a.hours, since.strftime("%Y-%m-%d %H:%M"), MODEL))
    rep, tin, tout, nimg, cands, cache = [], 0, 0, 0, {}, {}
    capped = set()   # accounts with more photos than --max-images: their read position is NOT moved forward, so a lineup under newer photos (e.g. arrival pictures) is not skipped
    sin, sout, nscreen, nskip = 0, 0, 0, 0
    lgc = {}   # X reads and Claude tokens per league (ncaa, ushl, pwhl, wjc), for the watchdog's per-league cost line
    def lgadd(k, **kw):
        dd = lgc.setdefault(k.split("_")[0] if "_" in k else "other", {})
        for f, v in kw.items(): dd[f] = dd.get(f, 0) + v
    now = datetime.datetime.now(datetime.timezone.utc)
    plan = None
    if a.use_state and not a.all_day and os.environ.get("GAMEDAY", "on").lower() != "off":
        plan = game_day_plan(html, list(acc), now)
        print("Game-day window: %d teams play today, %d checked all day (schedule not matched)\n" % (len(plan["games"]), len(plan["all_day"])))
    try:
        reads = json.load(open(READS))
    except Exception:
        reads = {}
    sources = []   # (team key, account, is_backup): each team's own account first, then its backup account if it has one
    for key, cfg in acc.items():
        sources.append((key, cfg, False))
        if isinstance(cfg, dict) and cfg.get("backup"):
            sources.append((key, {"handle": cfg["backup"]}, True))
    official_found = set()   # teams whose own account had a lineup in this run (their backup account is then not read)
    for key, cfg, backup in sources:
        handle, tx = (cfg, None) if isinstance(cfg, str) else (cfg["handle"], cfg.get("extra"))
        if tx and not tx.lstrip().startswith("-"): tx = None   # keyword filters hid lineup posts that used other words; only exclusions (e.g. "-final") are kept
        ntdp = None if isinstance(cfg, str) else cfg.get("ntdp")  # the NTDP account posts lines for both its U17 and U18 teams
        row = {"team": key, "handle": handle, "backup": backup, "status": "", "detail": ""}
        rep.append(row)
        try:
            cur = load_current(html, key)
            if not cur:
                row["status"], row["detail"] = "ERROR", "team not found in index.html"
                continue
            if backup and key in official_found:
                row["status"], row["detail"] = "skipped", "the team's own account had the lineup"
                continue
            tsince, sid = since, None
            ck = (handle, a.extra or tx or DEFAULT_EXTRA, not isinstance(cfg, str) and bool(cfg.get("replies")))
            if a.use_state:
                sid = state.get(skey(ck))
            if plan is not None and key not in plan["all_day"]:
                starts = [datetime.datetime.fromtimestamp(t, datetime.timezone.utc) for t in plan["games"].get(key, [])]
                live = [t for t in starts if t - BEFORE <= now <= t + AFTER]
                if not live:
                    row["status"] = "not game time"
                    row["detail"] = ("puck drop %s ET" % ", ".join(t.astimezone(ET).strftime("%-I:%M %p") for t in starts)) if starts else "no game today"
                    continue
                gday = min(live).astimezone(ET).date()
                if parse_game_date(cur["game"]) == gday and (backup or "not the team's own account" not in (cur.get("note") or "")):
                    row["status"], row["detail"] = "done for today", "this game's lineup is already on the site"
                    continue
                tsince = max(since, min(live) - LOOKBACK)
                if sid and id_time(sid) < tsince:
                    sid = None   # last read was on an earlier day: start from this game day instead of paying for everything since then
            row["_ck"] = list(ck)
            if ck not in cache:
                cache[ck] = recent_photo_posts(handle, tsince, ck[1], a.limit, ck[2], sid)
                lgadd(key, reads=cache[ck][1].get("posts", 0) + cache[ck][1].get("media", 0))
            posts, stats = cache[ck]
            row["fetched"] = stats
            if a.explore:
                row["status"] = "explore"
                row["detail"] = "%d media posts" % stats["posts"]
                row["posts"] = ["%s | %d photo(s) | %s" % (pdate(x["created"]), len(x["images"]), re.sub(r"\s+", " ", x["text"])[:120]) for x in posts]
                continue
            if not posts:
                row["status"] = "no photo posts"
                row["detail"] = "%d posts, %d with media (media types: %s)" % (stats["posts"], stats["with_media"], ", ".join(stats["types"]) or "none")
                continue
            seen = 0
            for p in posts:
                for url in p["images"]:
                    if seen >= a.max_images:
                        capped.add(ck)
                        break
                    seen += 1
                    rk = rkey(url, key)
                    old_rk = "%s|%s" % (url, key)   # key used before Dec 2026
                    if rk not in reads and old_rk in reads:
                        reads[rk] = reads[old_rk]
                    if rk in reads:                 # already read on an earlier run: no new Claude cost
                        img, mt, use = None, None, {}
                        lu = json.loads(json.dumps(reads[rk]))
                    else:
                        ans = "maybe"
                        if SCREEN_MODEL.lower() != "off":   # cheap first look: most photos (promos, scores, action shots) stop here
                            ans, what, suse = screen_image(url, "@" + handle, p["text"])
                            nscreen += 1
                            sin += suse.get("input_tokens", 0)
                            sout += suse.get("output_tokens", 0)
                            lgadd(key, haiku_in=suse.get("input_tokens", 0), haiku_out=suse.get("output_tokens", 0))
                        if ans == "no":
                            img, mt, use = None, None, {}
                            lu = {"is_lineup": False, "what": (what or "not a lineup") + " (quick check)"}
                            nskip += 1
                        else:
                            img, mt = fetch_image(url)
                            lu, use = read_lineup(img, mt, "@" + handle, p["text"], key)
                            nimg += 1
                        reads[rk] = json.loads(json.dumps(lu))
                        save_reads(reads)           # saved straight away, so a run that fails later never pays for this photo again
                    row.setdefault("saw", []).append((lu or {}).get("what"))
                    tin += use.get("input_tokens", 0)
                    tout += use.get("output_tokens", 0)
                    lgadd(key, tok_in=use.get("input_tokens", 0), tok_out=use.get("output_tokens", 0))
                    if lu and lu.get("is_lineup") and other_team(lu, cur):
                        row.setdefault("saw", [])[-1:] = ["another team's lineup card (skipped)"]   # e.g. the opponent's card posted beside the team's own
                    elif lu and lu.get("is_lineup") and not (ntdp and (lu.get("ntdp_team") or "") != ntdp) and not (key.startswith("ushl_") and re.search(r"\bCHL\b|prospect", str(lu.get("opponent") or ""), re.I)) and not (key.startswith("ushl_usntdp") and re.search(r"Canada|Sweden|Finland|Czech|Slovak|Switzerland|Germany|Russia|Latvia|Norway|Denmark|Austria|France|Belarus|Kazakhstan|Hungary|Japan|Italy|Poland|Team USA|National|Under-?\d|\bU-?(?:16|17|18|19|20|21|23)\b", str(lu.get("opponent") or ""), re.I)):  # USHL: skip the CHL-USA Prospects exhibition games
                        try:
                            fill_numbers(lu, cur)
                            normalize(lu, key)
                            fill_scratch_numbers(lu, key)   # a scratch with no number: the team's roster, otherwise #0
                            for grp in (lu.get("F") or []) + (lu.get("D") or []):   # an empty slot on the card (e.g. no 4th-line centre) is not a player
                                grp[:] = [q for q in grp if not (isinstance(q, list) and q and q[0] is None and not (q[1:] and q[1]))]
                            dn = {q[0] for grp in (lu.get("F") or []) + (lu.get("D") or []) for q in grp if isinstance(q, list) and q} | {q[0] for q in (lu.get("G") or []) if isinstance(q, list) and q}
                            lu["S"] = [q for q in (lu.get("S") or []) if not (isinstance(q, list) and q and q[0] in dn and q[0] not in (0, None))]   # a dressed player listed as a scratch too (St. Lawrence's card, Dec 10, 2026) is not a scratch
                        except Exception:
                            pass
                        row["post"] = "https://x.com/%s/status/%s" % (handle, p["id"])
                        row["image"] = url
                        row["posted"] = str(pdate(p["created"]))
                        row["opponent"], row["home_away"], row["game_date"] = lu.get("opponent"), lu.get("home_away"), lu.get("game_date")
                        row["uncertain"] = lu.get("uncertain") or []
                        bad = check(lu, key)
                        if bad:
                            row["status"], row["detail"] = "NEEDS REVIEW", "; ".join(bad)
                            row["raw"] = lu
                        else:
                            diffs = []
                            if nums(lu["F"]) != nums(cur["F"]):
                                diffs.append("forwards")
                            if nums(lu["D"]) != nums(cur["D"]):
                                diffs.append("defence")
                            if [p[0] for p in lu["G"]] != [p[0] for p in cur["G"]]:
                                diffs.append("goalies")
                            if lu.get("S") and {p2[0] for p2 in lu["S"]} != {p2[0] for p2 in cur["S"]}:
                                diffs.append("scratches")
                            new = sorted({p2[0] for p2 in flat(dict(lu, S=[]))} - cur["roster"]) if cur["roster"] else []   # scratches are not checked
                            if new and key.startswith(("ushl_", "pwhl_")):   # a new number is fine when that player is on the league's roster (the team website)
                                ros = ushl_roster(key)
                                known = {_nz("%s %s" % (f, l)) for n, f, l in ros}
                                by_num = {n: _nz(l) for n, f, l in ros}
                                # graphics often show only the last name ("#3 FECTEAU"): same number and last name on the league roster counts too
                                new = [n for n in new if not any(isinstance(q, list) and len(q) > 1 and q[0] == n and (_nz(q[1]) in known or (by_num.get(n) and _nz(q[1]).split()[-1:] == by_num[n].split()[-1:]))
                                                                  for q in flat(lu))]
                            row["new_numbers"] = new
                            row.pop("raw", None)
                            cd = parse_game_date(cur["game"])
                            new_game = bool(cd) and pdate(p["created"]) > cd   # same lines as the site, but posted for a newer game: still update the game line (and post it)
                            if backup and cd and pdate(p["created"]) <= cd and "team's lineup post" in (cur.get("note") or ""):
                                diffs, new_game = [], False   # the team's own lines for this game are already on the site: they win
                            row["status"] = "CHANGED" if (diffs or new_game) else "unchanged"
                            row["detail"] = ("differs in: " + ", ".join(diffs)) if diffs else ("same lines, new game" if new_game else "matches the site")
                            if new:
                                row["detail"] += "; numbers not on the site roster: %s" % new
                            row["lineup"] = {k: lu.get(k) for k in ("F", "D", "G", "S", "C", "A")}
                            row["current_game"] = cur["game"]
                            if diffs or new_game:
                                cands[key] = {"lu": lu, "cur": cur, "date": pdate(p["created"]), "row": row, "src": handle if backup else None,
                                              "img": img, "mt": mt, "url": url, "handle": handle, "text": p["text"]}
                            break
                if row["status"] in ("CHANGED", "unchanged"):
                    break
            if not row["status"]:
                row["status"] = "no lineup found"
                row["detail"] = "read %d photo(s), none was a lineup (saw: %s)" % (seen, "; ".join(str(x) for x in row.get("saw", [])))
        except Exception as e:
            row["status"], row["detail"] = "ERROR", str(e)[:300]
        if not backup and row["status"] in ("CHANGED", "unchanged"):
            official_found.add(key)
        if row["status"] in ("not game time", "done for today"):
            continue   # keep the log short: only teams that were actually checked are listed
        print("%-24s %-14s %s" % (key + (" (backup @%s)" % handle if backup else ""), row["status"], row["detail"]))
    print("\nPhotos read: %d, Claude tokens: %d in / %d out" % (nimg, tin, tout))
    print("Quick checks: %d photos, %d were not lineups (full reading skipped)" % (nscreen, nskip))
    print("Screen tokens (%s): %d in / %d out" % (SCREEN_MODEL, sin, sout))
    print("X posts read: %d" % sum(v[1].get("posts", 0) for v in cache.values()))   # for the watchdog's daily cost estimate
    print("X media read: %d" % sum(v[1].get("media", 0) for v in cache.values()))   # X also bills each image returned
    for lg, dd in sorted(lgc.items()):
        print("League cost %s: %s" % (lg, " ".join("%s=%d" % kv for kv in sorted(dd.items()))))
    applied = set()
    if a.apply and cands:
        today = datetime.datetime.now(ET).date()
        new_html, done, text = apply_changes(html, cands, today)
        applied = set(done)
        if done:   # second, independent reading of every lineup that just went on the site
            cin = cout = 0
            for k in done:
                i2, o2 = second_read(cands[k], k)
                cin, cout = cin + i2, cout + o2
                print("League cost %s: opus_in=%d opus_out=%d" % (k.split("_")[0], i2, o2))
            print("Second-read tokens (%s): %d in / %d out" % (CHECK_MODEL, cin, cout))
        print("\nApplied to index.html: %s" % (", ".join(done) or "nothing"))
        if done:
            open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8", newline="\r\n" if b"\r\n" in open(os.path.join(ROOT, "index.html"), "rb").read(4096) else "\n").write(new_html)   # keep the page's own line endings
            open(os.path.join(HERE, "_pr_body.md"), "w", encoding="utf-8").write(text)
        smp = os.environ.get("GITHUB_STEP_SUMMARY")
        if smp:
            with open(smp, "a") as f:
                f.write("### Pull request text\n\n" + text + "\n\n")
    if a.use_state:
        bad = capped | {tuple(r["_ck"]) for r in rep if r.get("_ck") and (r["status"] in ("ERROR", "NEEDS REVIEW") or (r["status"] == "CHANGED" and r["team"] not in applied))}   # keep reading these posts until they work
        for ck, val in cache.items():
            if ck not in bad and val[1].get("newest_id"):
                state[skey(ck)] = val[1]["newest_id"]
        state["confirm"] = dict(list(CONFIRM.items())[-100:])
        json.dump(state, open(STATE, "w"))
    save_reads(reads)
    json.dump({"generated": datetime.datetime.utcnow().isoformat() + "Z", "model": MODEL, "photos_read": nimg, "tokens_in": tin, "tokens_out": tout, "teams": rep},
              open(os.path.join(HERE, "_watch_report.json"), "w"), indent=1)
    sm = os.environ.get("GITHUB_STEP_SUMMARY")
    if sm:
        with open(sm, "a") as f:
            f.write("### NCAA lines watcher (dry run)\n\nPhotos read: %d, tokens %d in / %d out\n\n| Team | Status | Detail | Post |\n|---|---|---|---|\n" % (nimg, tin, tout))
            for r in rep:
                f.write("| %s | %s | %s | %s |\n" % (r["team"], r["status"], r["detail"].replace("|", "/"), r.get("post", "")))
            for r in rep:
                if r.get("posts"):
                    f.write("\n<b>%s - media posts</b>\n<pre>%s</pre>\n" % (r["team"], "\n".join(r["posts"]).replace("&", "&amp;").replace("<", "&lt;")))
                if r.get("lineup") and r["status"] == "CHANGED":
                    f.write("\n<b>%s - read from %s</b>\n<pre>%s</pre>\n" % (r["team"], r.get("image", ""), json.dumps(r["lineup"])[:2500].replace("&", "&amp;").replace("<", "&lt;")))
                if r.get("raw") is not None:
                    f.write("\n<b>%s - what Claude returned</b>\n<pre>%s</pre>\n" % (r["team"], json.dumps(r["raw"])[:2500].replace("&", "&amp;").replace("<", "&lt;")))


if __name__ == "__main__":
    main()
