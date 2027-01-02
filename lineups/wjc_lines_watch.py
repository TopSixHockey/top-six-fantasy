#!/usr/bin/env python3
"""World Juniors lines watcher: reads the lineups the IIHF publishes for each game (game-center-api.iihf.com, the data behind the lineups page
on iihf.com; owner decision Dec 31, 2026, replacing @OnTheFly1515's graphics on X, which are now only a fallback if the IIHF cannot be reached)
and puts them on the site.

Runs in GitHub Actions (no computer needed). Each run:
  1. looks at the World Juniors schedule below; if no game starts within the next WINDOW minutes, it stops (no X or Claude cost),
  2. reads @OnTheFly1515's new posts with photos (X API, app-only Bearer token),
  3. has Claude read each "Line Combinations" graphic (one graphic per team), and a second, independent reading checks it,
  4. writes the team's block (wjc_<team>) in index.html, keeping the site's name spellings, and moves stat pop-ups and
     captain letters to a player's new number when his number changed,
  5. prints captions for the X poster in lineups/_wjc_post.json (the workflow posts them when posting is switched on).

Secrets: X_BEARER_TOKEN, ANTHROPIC_API_KEY. Neither is ever printed.
  python lineups/wjc_lines_watch.py [--apply] [--hours 6] [--force]
"""
import argparse, datetime, json, os, re, sys, unicodedata
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from ncaa_lines_watch import recent_photo_posts, fetch_image, http  # noqa: E402

import base64  # noqa: E402

ET = ZoneInfo("America/Toronto")
HANDLE = "OnTheFly1515"
MODEL = os.environ.get("LINES_MODEL", "claude-sonnet-5-5")
CHECK_MODEL = os.environ.get("CHECK_MODEL", "claude-opus-5-5")
WINDOW = 60           # minutes before puck drop when reading starts (owner rule Dec 31, 2026: from 1 hour before, every 10 minutes)
AFTER = 120           # keep reading until this many minutes after puck drop: a late lineup still goes on the site
LATE_POST_MIN = 20    # owner rule (Jan 2, 2027): posted to X only up to this many minutes after puck drop
STATE = os.path.join(HERE, "wjc_watch_state.json")

TEAMS = {"canada": "wjc_canada", "united states": "wjc_usa", "usa": "wjc_usa", "sweden": "wjc_sweden", "finland": "wjc_finland",
         "czechia": "wjc_czechia", "czech republic": "wjc_czechia", "slovakia": "wjc_slovakia", "switzerland": "wjc_switzerland",
         "germany": "wjc_germany", "latvia": "wjc_latvia", "norway": "wjc_norway"}
NAME = {"wjc_canada": "Canada", "wjc_usa": "USA", "wjc_sweden": "Sweden", "wjc_finland": "Finland", "wjc_czechia": "Czechia",
        "wjc_slovakia": "Slovakia", "wjc_switzerland": "Switzerland", "wjc_germany": "Germany", "wjc_latvia": "Latvia", "wjc_norway": "Norway"}
TAG = {"wjc_canada": "#WorldJuniors #TeamCanada", "wjc_usa": "#WorldJuniors #USAHockey", "wjc_sweden": "#WorldJuniors #JuniorKronorna",
       "wjc_finland": "#WorldJuniors #Leijonat", "wjc_czechia": "#WorldJuniors #CzechHockey", "wjc_slovakia": "#WorldJuniors #SlovakiaHockey",
       "wjc_switzerland": "#WorldJuniors #SwissHockey", "wjc_germany": "#WorldJuniors #GermanHockey", "wjc_latvia": "#WorldJuniors #LatvianHockey",
       "wjc_norway": "#WorldJuniors #HockeyGutta"}
CODE = {"CAN": "wjc_canada", "USA": "wjc_usa", "SWE": "wjc_sweden", "FIN": "wjc_finland", "CZE": "wjc_czechia", "SVK": "wjc_slovakia",
        "SUI": "wjc_switzerland", "GER": "wjc_germany", "LAT": "wjc_latvia", "NOR": "wjc_norway"}

# Every game, Eastern time (from the IIHF schedule: Alberta time + 1 h). Playoff games have no teams yet ("" = any team): the graphic says who plays.
GAMES = [("2026-12-23 21:00", "CZE", "USA", True),
         ("2026-12-26 13:00", "CZE", "NOR"), ("2026-12-26 15:30", "SWE", "FIN"), ("2026-12-26 18:00", "CAN", "SUI"), ("2026-12-26 20:30", "USA", "GER"),
         ("2026-12-27 13:00", "LAT", "CZE"), ("2026-12-27 15:30", "SVK", "SWE"), ("2026-12-27 18:00", "SUI", "NOR"), ("2026-12-27 20:30", "GER", "FIN"),
         ("2026-12-28 15:30", "SVK", "USA"), ("2026-12-28 18:00", "CAN", "LAT"),
         ("2026-12-29 13:00", "SUI", "CZE"), ("2026-12-29 15:30", "FIN", "USA"), ("2026-12-29 18:00", "NOR", "CAN"), ("2026-12-29 20:30", "SWE", "GER"),
         ("2026-12-30 14:00", "NOR", "LAT"), ("2026-12-30 17:30", "GER", "SVK"),
         ("2026-12-31 13:00", "LAT", "SUI"), ("2026-12-31 15:30", "FIN", "SVK"), ("2026-12-31 18:00", "CZE", "CAN"), ("2026-12-31 20:30", "USA", "SWE"),
         ("2027-01-02 11:00", "", ""), ("2027-01-02 13:00", "", ""), ("2027-01-02 15:30", "", ""), ("2027-01-02 18:00", "", ""), ("2027-01-02 20:30", "", ""),
         ("2027-01-04 16:30", "", ""), ("2027-01-04 20:30", "", ""), ("2027-01-05 16:30", "", ""), ("2027-01-05 20:30", "", "")]

PROMPT = """This image was posted on X by @OnTheFly1515 (post text: "@@TEXT@@"). It may be a World Juniors (IIHF U20) line-combination graphic for ONE national team: a header with the country name, "VS <opponent>", the date and time, then FORWARDS (rows of three: left wing, centre, right wing), DEFENCEMEN (pairs, two per row), GOALTENDERS, and a "Scratches:" line at the bottom.
Return ONLY a JSON object, no other text:
{"is_lineup": true or false,
 "team": "country name in the header",
 "opponent": "country after VS, or null",
 "pre_tournament": true if the header says pre-tournament/exhibition, else false,
 "game_date": "YYYY-MM-DD" or null,
 "game_time": "time as written, e.g. 7:00 PM EST" or null,
 "F": forward rows in order, each a list of the players in that row left to right, each player [number, "First Last"]; a row with a single forward (the 13th forward) is a one-player list,
 "D": defence rows in order, each a list of the players in that row (2, or 1 for a lone defenceman),
 "G": goalies left to right (starter first), each [number, "First Last"],
 "S": the players on the Scratches line, each [number, "First Last"], or [] if it says None,
 "uncertain": ["short note for anything hard to read"]}
Copy numbers and names exactly as shown, with accents (first name above the last name in the graphic; some last names have two words). Never guess: use null for anything unreadable and say so in "uncertain"."""


def nz(s):
    # the IIHF writes Norwegian/Danish letters out: å -> aa, æ -> ae (Gagnås = GAGNAAS)
    s = (s or "").replace("ø", "o").replace("Ø", "O").replace("å", "aa").replace("Å", "Aa").replace("æ", "ae").replace("Æ", "Ae")
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower())


def claude_read(img, mt, text, model):
    payload = {"model": model, "max_tokens": 2500, "messages": [{"role": "user", "content": [
        {"type": "image", "source": {"type": "base64", "media_type": mt, "data": base64.b64encode(img).decode()}},
        {"type": "text", "text": PROMPT.replace("@@TEXT@@", re.sub(r"\s+", " ", text)[:200].replace('"', "'"))}]}]}
    body, _ = http("https://api.anthropic.com/v1/messages", {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01",
                                                               "content-type": "application/json"}, json.dumps(payload).encode(), 180)
    r = json.loads(body)
    txt = "".join(b.get("text", "") for b in r.get("content", []) if b.get("type") == "text")
    m = re.search(r"\{.*\}", txt, re.S)
    return json.loads(m.group(0)) if m else None


IIHF_URL = "https://game-center-api.iihf.com/game-center/tournaments/781/games/%d/lineups"
IIHF_GAMES = 40       # game numbers 1..40 cover the whole tournament
IIHF_DONE = ("finished", "final", "official", "closed", "ended")
IIHF_ROSTER = "https://game-center-api.iihf.com/game-center/tournaments/781/teams/%s/roster"
_ROSTERS = {}


def iihf_roster(code):
    """The team's tournament roster from the IIHF ([] when it cannot be read)."""
    if code not in _ROSTERS:
        try:
            body, _ = http(IIHF_ROSTER % code, {"User-Agent": "Mozilla/5.0 (TopSixLinesWatcher)", "Accept": "application/json"}, None, 30)
            _ROSTERS[code] = json.loads(body).get("players") or []
        except Exception as e:
            print("IIHF roster for %s not readable (%s): no scratches" % (code, str(e)[:80])); _ROSTERS[code] = []
    return _ROSTERS[code]


def iihf_scratches(code, players):
    """Owner rule (Jan 2, 2027): a scratch is anyone on the IIHF roster who is not on the game's lineup."""
    dressed = {str(int(p["number"])) for p in players if str(p.get("number", "")).isdigit()}
    out = [[int(p["number"]), (iihf_name(p.get("givenName")) + " " + iihf_name(p.get("familyName"))).strip()]
           for p in iihf_roster(code) if str(p.get("number", "")).isdigit() and str(int(p["number"])) not in dressed]
    return sorted(out)


def iihf_name(s):
    return " ".join("-".join(w.capitalize() for w in t.split("-")) for t in (s or "").split())


def iihf_side(players):
    """The IIHF's list for one team -> {"F": rows, "D": rows, "G": [...], "S": []}.
    Each player has line (0 = goalies, 1-5), slot (1-2 defence, 3-4-5 = left wing / centre / right wing, goalies 1 = starter, 2 = backup).
    Line 5 holds the 13th forward and the 7th defenceman (a team may list the 7th defenceman on line 4 instead: both are the same lineup)."""
    def pl(p): return [int(p["number"]), (iihf_name(p.get("givenName")) + " " + iihf_name(p.get("familyName"))).strip()]
    F, D = [], []
    for ln in sorted({p["line"] for p in players if p["line"] > 0}):
        ps = sorted((p for p in players if p["line"] == ln), key=lambda p: p["slot"])
        f = [pl(p) for p in ps if p["position"] != "D"]
        d = [pl(p) for p in ps if p["position"] == "D"]
        if f: F.append(f)
        if d: D.append(d)
    G = [pl(p) for p in sorted((p for p in players if p["position"] == "GK"), key=lambda p: p["slot"])]
    caps = {str(int(p["number"])): p["captaincy"] for p in players if p.get("captaincy") in ("C", "A")}
    return {"F": F, "D": D, "G": G, "S": [], "caps": caps}


def iihf_posts(soon, state, want, force):
    """Stand-ins for X posts (one per team with published lines) so the rest of main() works unchanged: each reading is put in the
    reads cache under the post's id. Returns None when the IIHF cannot be reached (the caller then falls back to X)."""
    import hashlib
    cache = state.setdefault("reads", {})
    pairs = {frozenset(ks): t for t, ks in soon if len(ks) == 2}
    playoff = any(not ks for _, ks in soon)
    posts, misses, reached = [], 0, False
    for n in range(1, IIHF_GAMES + 1):
        try:
            body, _ = http(IIHF_URL % n, {"User-Agent": "Mozilla/5.0 (TopSixLinesWatcher)", "Accept": "application/json"}, None, 30)
            g = json.loads(body)
        except Exception as e:
            misses += 1
            if misses >= 3:
                if not reached:
                    print("IIHF not reachable (%s); falling back to X" % e); return None
                break
            continue
        reached = True
        hk, gk = CODE.get(g.get("homeTeamCode")), CODE.get(g.get("guestTeamCode"))
        if not hk or not gk: continue
        if (g.get("status") or "").lower() in IIHF_DONE and not force: continue
        t = pairs.get(frozenset((hk, gk)))
        if not force and t is None and not playoff: continue   # not a game in the window
        if t is None:   # an older game (read with --force): its date from the schedule, not today's
            sch = [x for x in GAMES if {CODE.get(x[1]), CODE.get(x[2])} == {hk, gk}]
            if sch: t = datetime.datetime.strptime(sch[-1][0], "%Y-%m-%d %H:%M").replace(tzinfo=ET)
        if not force and not ({hk, gk} & want): continue
        gd = (t or datetime.datetime.now(ET)).date().isoformat()
        for side, key, opp in (("home", hk, gk), ("guest", gk, hk)):
            pl = g.get(side) or []
            if not pl or (key not in want and not force): continue
            if not force and any(d.startswith("iihf%d%s" % (n, key[4:8])) for d in state.get("done", [])): continue   # already on the site and posted: stop checking this team for this game
            lu = iihf_side(pl)
            lu["S"] = iihf_scratches(g.get("homeTeamCode") if side == "home" else g.get("guestTeamCode"), pl)
            lu.update({"is_lineup": True, "team": NAME[key], "opponent": NAME[opp], "pre_tournament": False,
                       "game_date": gd, "game_time": None, "uncertain": []})
            pid = "iihf%d%s%s" % (n, key[4:8], hashlib.md5(json.dumps([lu["F"], lu["D"], lu["G"], lu["caps"], lu["S"]]).encode()).hexdigest()[:8])
            cache[pid + "|iihf"] = lu
            posts.append({"id": pid, "text": "line combination (IIHF)", "images": ["iihf"]})
    print("IIHF: lines published for %d team(s)" % len(posts))
    return list(reversed(posts))   # main() walks the list oldest-first (reversed)


def shape(lu):
    """Numbers only, line by line, for comparing two readings."""
    return [[[p[0] for p in row] for row in lu.get(k) or []] for k in ("F", "D")] + [[p[0] for p in lu.get("G") or []], sorted(p[0] for p in lu.get("S") or [])]


def check(lu):
    errs = []
    F, D, G = lu.get("F") or [], lu.get("D") or [], lu.get("G") or []
    allp = [p for row in F + D for p in row] + list(G) + list(lu.get("S") or [])
    if sum(len(r) for r in F) < 11: errs.append("fewer than 11 forwards")      # owner rule (Dec 30, 2026): 11 forwards or 5 defencemen is normal
    if sum(len(r) for r in D) < 5: errs.append("fewer than 5 defencemen")
    if not 1 <= len(G) <= 3: errs.append("goalies: %d" % len(G))
    if any(len(r) > 3 for r in F) or any(len(r) > 2 for r in D): errs.append("row too long")
    for p in allp:
        if not isinstance(p, list) or len(p) != 2 or not isinstance(p[0], int) or not p[1]:
            errs.append("unreadable player %r" % (p,))
    n = [p[0] for p in allp if isinstance(p, list) and p and isinstance(p[0], int) and p[0] != 0]   # several players with no number (#0) is fine
    if len(n) != len(set(n)): errs.append("duplicate numbers")
    return errs


# ---------- index.html ----------
def block_span(html, key):
    i = html.find(" %s: {\n" % key)
    if i < 0: raise ValueError("no block for " + key)
    m = re.compile(r"\n \},?").search(html, i)   # the last team in the list has no comma after it
    if not m: raise ValueError("no end of block for " + key)
    return i, m.end()


def site_players(block):
    return [(int(a), b, c) for a, b, c in re.findall(r'\[(\d+),"([^"]*)","([^"]*)"\]', block)]


def _toks(s):
    return [nz(t) for t in re.split(r"[\s\-]+", s or "") if nz(t)]


def split_name(full, site, popnames):
    """Keep the site's spelling for a player the site already has (same last word of the last name, and the same first
    three letters of the first name when two players share a last name); otherwise split the graphic's name."""
    parts = full.split()
    ft = _toks(full)
    if ft:
        cand = [(f, l) for f, l in site + popnames if _toks(l) and _toks(l)[-1] == ft[-1]]
        if len(cand) > 1:
            cand = [(f, l) for f, l in cand if nz(f)[:3] == ft[0][:3]] or cand[:0]
        if len({nz(f + l) for f, l in cand}) == 1:
            return cand[0]
    if len(parts) == 1: return "", parts[0]
    return parts[0], " ".join(parts[1:])


def js_row(n, f, l):
    return "[%d,%s,%s]" % (n, json.dumps(f, ensure_ascii=False), json.dumps(l, ensure_ascii=False))


def write_block(key, lu, site, popnames, note, updated):
    def P(p): f, l = split_name(p[1], site, popnames); return js_row(p[0], f, l)
    F = [r for r in lu["F"] if r]
    rows = []
    for r in F:
        if len(r) == 3: rows.append("[" + ",".join(P(p) for p in r) + "]")
        elif len(r) == 1: rows.append("[null," + P(r[0]) + ",null]")
        else: rows.append("[" + ",".join(P(p) for p in r) + ",null]")
    D = "[" + ",".join("[" + ",".join(P(p) for p in r) + "]" for r in lu["D"] if r) + "]"
    G = "[" + ",".join(P(p) for p in lu["G"]) + "]"
    S = ("[" + ",".join(P(p) for p in lu["S"]) + "]") if lu.get("S") else "null"
    return (" %s: {\n  game: \"\", updated: %s,\n  note: %s,\n  F: [\n   %s\n  ],\n  D: %s,\n  G: %s,\n  S: %s\n },"
            % (key, json.dumps(updated), json.dumps(note, ensure_ascii=False), ",\n   ".join(rows), D, G, S))


def popup_lines(html):
    return [m for m in re.finditer(r"\(function \(\) \{ var ([A-Z]) = (\{.*?\}); for \(var k in \1\)", html)]


def remap_numbers(html, key, moves, report):
    """moves: {old_number: new_number}. Moves pop-up entries and captain letters. Keeps every other byte as it was."""
    if not moves: return html
    for m in reversed(popup_lines(html)):
        raw = m.group(2)
        try: W = json.loads(raw)
        except Exception: continue
        if key not in W: continue
        if json.dumps(W, ensure_ascii=False, separators=(",", ":")) != raw:
            report.append("pop-ups for %s are not in the usual format; numbers left as they were" % key); continue
        old = W[key]; new = {}
        for k, v in old.items():
            n = int(k) if k.isdigit() else None
            new[str(moves[n]) if n in moves else k] = v
        W[key] = new
        html = html[:m.start(2)] + json.dumps(W, ensure_ascii=False, separators=(",", ":")) + html[m.end(2):]
    lines = html.split("\n")
    for i, ln in enumerate(lines):   # captains: the one line that holds "wjc_canada":{...} with C/A letters
        if '"wjc_canada":{' in ln and ':"C"' in ln:
            m = re.search(r'"%s":(\{[^{}]*\})' % key, ln)
            if m:
                cap = json.loads(m.group(1))
                ncap = {str(moves.get(int(k), int(k))): v for k, v in cap.items()}
                if ncap != cap:
                    lines[i] = ln[:m.start(1)] + json.dumps(ncap, separators=(",", ":")) + ln[m.end(1):]
                    report.append("captain letters moved for %s" % key)
            break
    html = "\n".join(lines)
    return html


def rekey_named(html, key, players, report):
    """Pop-ups kept under "number|First Last" (players with no number, or two players with one number)
    follow the player to his new number. players: [(number, "First Last")]."""
    want = {nz(nm): (n, nm) for n, nm in players}
    for m in reversed(popup_lines(html)):
        raw = m.group(2)
        try: W = json.loads(raw)
        except Exception: continue
        if key not in W or json.dumps(W, ensure_ascii=False, separators=(",", ":")) != raw: continue
        new, moved = {}, []
        for k, v in W[key].items():
            if "|" in k:
                o, nm = k.split("|", 1)
                hit = want.get(nz(nm))
                if hit and str(hit[0]) != o and ("%d|%s" % (hit[0], nm)) not in W[key]:
                    k = "%d|%s" % (hit[0], nm); moved.append(k)
            new[k] = v
        if moved:
            W[key] = new
            html = html[:m.start(2)] + json.dumps(W, ensure_ascii=False, separators=(",", ":")) + html[m.end(2):]
            report.append("%s pop-ups moved to new numbers: %s" % (NAME.get(key, key), ", ".join(moved)))
    return html


def popup_names(html, key):
    out = []
    for m in popup_lines(html):
        try: W = json.loads(m.group(2))
        except Exception: continue
        for k in (W.get(key) or {}):
            if "|" in k:
                nm = k.split("|", 1)[1].split()
                out.append((nm[0], " ".join(nm[1:])))
    return out


def popup_numbers(html, key):
    out = set()
    for m in popup_lines(html):
        try: W = json.loads(m.group(2))
        except Exception: continue
        out |= set((W.get(key) or {}).keys())
    return out


def apply_caps(html, key, caps, numbers, report):
    """Captain and assistant letters the IIHF lists for this game (owner decision Dec 31, 2026: use the IIHF's when it has them).
    For every player in the game's lineup the IIHF's letter (or none) replaces the old one; players not dressed keep theirs."""
    if not caps: return html, False
    lines = html.split("\n")
    for i, ln in enumerate(lines):
        if '"wjc_canada":{' in ln and ':"C"' in ln:
            m = re.search(r'"%s":(\{[^{}]*\})' % key, ln)
            if not m: break
            old = json.loads(m.group(1))
            new = {k: v for k, v in old.items() if int(k) not in numbers}
            new.update({k: v for k, v in caps.items() if int(k) in numbers})
            if new == old: return html, False
            lines[i] = ln[:m.start(1)] + json.dumps(new, separators=(",", ":")) + ln[m.end(1):]
            report.append("%s captain letters from the IIHF: %s" % (NAME.get(key, key), ", ".join("#%s %s" % kv for kv in sorted(caps.items(), key=lambda kv: int(kv[0])))))
            return "\n".join(lines), True
    return html, False


def fmt_md(d):
    return d.strftime("%b ") + str(d.day)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--hours", type=float, default=6)
    ap.add_argument("--force", action="store_true", help="read even if no game is close")
    a = ap.parse_args()
    now = datetime.datetime.now(ET)
    soon = []
    for g in GAMES:
        t = datetime.datetime.strptime(g[0], "%Y-%m-%d %H:%M").replace(tzinfo=ET)
        if t - datetime.timedelta(minutes=WINDOW) <= now <= t + datetime.timedelta(minutes=AFTER):
            soon.append((t, [CODE[c] for c in g[1:3] if c]))
    if not soon and not a.force:
        print("No World Juniors game in the next %d minutes; nothing to read." % WINDOW); return 0
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8", newline="").read()
    crlf = html.count("\r\n") > html.count("\n") // 2   # the file is sometimes saved with Windows line endings (GitHub web editor)
    html = html.replace("\r\n", "\n")
    want = set(k for _, ks in soon for k in ks) or set(NAME)
    if any(not ks for _, ks in soon): want = set(NAME)
    if a.force: want = set(NAME)
    state = {}
    if os.path.exists(STATE):
        try: state = json.load(open(STATE))
        except Exception: state = {}
    since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=a.hours)
    posts = iihf_posts(soon, state, want, a.force)
    if posts is None:   # the IIHF could not be reached: read On The Fly on X as before
        posts, info = recent_photo_posts(HANDLE, since, limit=20, since_id=None)
    done = set(state.get("done", []))
    print("Lineup sources to read: %d" % len(posts))
    changed, report, captions = [], [], {}
    caps_changed = False
    for p in reversed(posts):   # oldest first, so a later post for the same team wins
        if "line combination" not in p["text"].lower():
            continue
        for url in p["images"]:
            rk = p["id"] + "|" + url
            if rk in done and not a.force: continue
            cache = state.setdefault("reads", {})
            if rk in cache:   # read before (each photo is paid for once)
                lu = cache[rk]
                if lu is None: continue
            else:
                img, mt = fetch_image(url)
                lu = claude_read(img, mt, p["text"], MODEL)
                if not lu or not lu.get("is_lineup"):
                    print("Not a lineup:", url); cache[rk] = None; continue
                if TEAMS.get((lu.get("team") or "").strip().lower()) and not check(lu):
                    lu2 = claude_read(img, mt, p["text"], CHECK_MODEL)
                    if not lu2 or shape(lu2) != shape(lu):
                        report.append("%s: the second reading did not match the first; not used (it will be read again next run)" % lu.get("team")); continue
                cache[rk] = lu
            key = TEAMS.get((lu.get("team") or "").strip().lower())
            if not key:
                report.append("unknown team %r in %s" % (lu.get("team"), url)); done.add(rk); continue
            if key not in want and not a.force:
                print("Skip %s (no %s game soon)" % (key, NAME[key])); continue
            errs = check(lu)
            if errs:
                report.append("%s: reading failed checks (%s); not used" % (NAME[key], "; ".join(errs))); cache.pop(rk, None); continue
            if lu.get("uncertain"):
                report.append("%s notes: %s" % (NAME[key], "; ".join(map(str, lu["uncertain"]))))
            opp_key = TEAMS.get((lu.get("opponent") or "").strip().lower())
            opp = NAME.get(opp_key, (lu.get("opponent") or "").title())
            gd = None
            try: gd = datetime.date.fromisoformat(lu.get("game_date") or "")
            except Exception: gd = now.date()
            exh = bool(lu.get("pre_tournament"))
            note = "These lines are for the %sgame against %s on %s." % ("exhibition " if exh else "", opp, fmt_md(gd))
            updated = now.strftime("%b ") + str(now.day) + now.strftime(", %Y")
            s, e = block_span(html, key)
            old_block = html[s:e]
            site = [(f, l) for _, f, l in site_players(old_block)]
            pop = popup_names(html, key)
            # number changes for players already on the site (matched by name)
            moves = {}
            sp = site_players(old_block)
            shared = {n for n, _, _ in sp if n and sum(1 for m_, _, _ in sp if m_ == n) > 1}   # two players with one number: don't move it
            oldnum = {nz(f + l): n for n, f, l in sp if n and n not in shared}
            allp = [q for row in (lu["F"] + lu["D"]) for q in row] + lu["G"] + (lu.get("S") or [])
            for q in allp:
                f, l = split_name(q[1], site, pop)
                o = oldnum.get(nz(f + l))
                if o is not None and o != q[0]: moves[o] = q[0]
            new_block = write_block(key, lu, site, pop, note, updated)
            if not old_block.endswith(","): new_block = new_block[:-1]
            if new_block == old_block:
                html, cc = apply_caps(html, key, lu.get("caps"), {q[0] for q in allp if q[0]}, report); caps_changed = caps_changed or cc
                print("%s: already up to date" % NAME[key]); done.add(rk); continue
            html = html[:s] + new_block + html[e:]
            html = remap_numbers(html, key, moves, report)
            html = rekey_named(html, key, [(q[0], " ".join(split_name(q[1], site, pop))) for q in allp], report)
            html, cc = apply_caps(html, key, lu.get("caps"), {q[0] for q in allp if q[0]}, report); caps_changed = caps_changed or cc
            have = popup_numbers(html, key)
            missing = ["#%d %s" % (q[0], q[1]) for q in allp if str(q[0]) not in have and not any(k.split("|")[0] == str(q[0]) and nz(k.split("|", 1)[1]) == nz(q[1]) for k in have if "|" in k)]
            if missing: report.append("%s players with no stat pop-up yet: %s" % (NAME[key], ", ".join(missing)))
            print("%s vs %s: new lines (%s)%s" % (NAME[key], opp, note, (" | numbers moved: %s" % moves) if moves else ""))
            changed.append(key); done.add(rk)
            when = fmt_md(gd) + ", %d" % gd.year       # the caption carries the year: "Jan 1, 2027"
            # the time comes from the schedule above (Eastern, IIHF times), not the graphic
            st = [datetime.datetime.strptime(g[0], "%Y-%m-%d %H:%M") for g in GAMES if g[0][:10] == gd.isoformat() and key in [CODE.get(c) for c in g[1:3]]]
            if not st:   # medal-round games have no teams in the schedule: take the scheduled game nearest the graphic's time
                m = re.search(r"(\d{1,2})(?::(\d\d))?\s*([AP])\.?M", (lu.get("game_time") or "").upper())
                if m:
                    gm = (int(m.group(1)) % 12 + (12 if m.group(3) == "P" else 0)) * 60 + int(m.group(2) or 0)
                    cands = [datetime.datetime.strptime(g[0], "%Y-%m-%d %H:%M") for g in GAMES if g[0][:10] == gd.isoformat() and not any(g[1:3])]
                    cands = [c for c in cands if abs(c.hour * 60 + c.minute - gm) <= 150]
                    if cands: st = [min(cands, key=lambda c: abs(c.hour * 60 + c.minute - gm))]
            if st: when += " · " + st[0].strftime("%I:%M %p").lstrip("0") + " ET"
            elif lu.get("game_time"): when += " · " + re.sub(r"\s*(EST|EDT|ET)$", " ET", lu["game_time"].strip())
            if st and now.replace(tzinfo=None) > st[0] + datetime.timedelta(minutes=LATE_POST_MIN):
                print("%s: more than %d minutes after puck drop: on the site, not posted to X" % (NAME[key], LATE_POST_MIN)); continue
            captions[key] = "🏒 %s lines vs %s\nWorld Juniors%s\n%s\n\n%s" % (NAME[key], opp, " pre-tournament action" if exh else "", when, TAG[key])
    if not a.apply: done = set(state.get("done", []))   # a dry run never marks a post as handled
    state["done"] = sorted(done)[-400:]
    state["reads"] = dict(list(state.get("reads", {}).items())[-200:])
    json.dump(state, open(STATE, "w"))
    if a.apply and (changed or caps_changed):
        open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8", newline="").write(html.replace("\n", "\r\n") if crlf else html)
    json.dump({"changed": changed, "captions": captions, "report": report}, open(os.path.join(HERE, "_wjc_post.json"), "w"), ensure_ascii=False)
    for r in report: print("NOTE:", r)
    print("Updated:", ", ".join(NAME[k] for k in changed) or "nothing", "(applied)" if a.apply else "(dry run)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
