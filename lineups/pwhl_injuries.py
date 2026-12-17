#!/usr/bin/env python3
"""PWHL injuries for Top Six Hockey: players on long-term injured reserve (LTIR).

The PWHL has no injury report. Teams announce every LTIR move in a news release on thepwhl.com, so this
reads the league's news page once a day (overnight), opens each new release that mentions LTIR, and keeps the list of players
currently on LTIR in lineups/pwhl_injuries.json. The list is written into index.html as INJ.PWHL, which
the site already uses for the injury cross in the scratches and the "Injury" row in player pop-ups.

What it understands in a release:
  - placements: "... forward Sarah Wozniewicz has been placed on long-term injured reserve (LTIR)."
    (also several players in one sentence, and roster releases that mark LTIR players with ** or an
    "LTIR (3)" heading)
  - activations: "... activated ... from long-term injured reserve" -> the player is removed
  - the injury ("upper-body injury"), "retroactive to Dec. 13", and "will not compete this season"
A player is also removed as soon as she dresses in a game after her LTIR date (the lineup shows she's back).

lineups/pwhl_injuries.json can be edited by hand: each player is an object in "players". Set
"personal": true for a non-injury absence, "season": true for out for the season, or delete an entry.
URLs in "seen" are never read again.

Usage from update_lineups.py:  src, changed = pwhl_injuries.refresh(src, state, now, update_inj)
Standalone test:               python lineups/pwhl_injuries.py --dry
"""
import datetime, html as H, json, os, re, sys, unicodedata, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "lineups", "pwhl_injuries.json")
BASE = "https://www.thepwhl.com"
NEWS = BASE + "/en/news"
UA = {"User-Agent": "Mozilla/5.0 (TopSixHockey lineup bot)"}
RUN_HOURS = (1, 6)               # once a day, overnight: the first lineup-bot run between 1 and 6 AM Eastern
LTIR_DAYS = 28                   # 2026-27: a player on LTIR must sit out at least 28 days
SEASON_START = "2026-12-03"      # LTIR placed before roster compliance (Dec. 3) counts from that day
MAX_NEW = 25                     # articles opened per run, at most

TEAM_SLUG = {"boston-fleet": "pwhl_boston", "detroit-clutch": "pwhl_detroit", "hamilton-havoc": "pwhl_hamilton",
             "minnesota-frost": "pwhl_minnesota", "montreal-victoire": "pwhl_montreal", "new-york-sirens": "pwhl_newyork",
             "ottawa-charge": "pwhl_ottawa", "san-jose-sea-lions": "pwhl_sanjose", "seattle-torrent": "pwhl_seattle",
             "toronto-sceptres": "pwhl_toronto", "vancouver-goldeneyes": "pwhl_vancouver", "vegas-vanguards": "pwhl_vegas"}
TEAM_WORDS = [("boston", "pwhl_boston"), ("fleet", "pwhl_boston"), ("detroit", "pwhl_detroit"), ("clutch", "pwhl_detroit"),
              ("hamilton", "pwhl_hamilton"), ("havoc", "pwhl_hamilton"), ("minnesota", "pwhl_minnesota"), ("frost", "pwhl_minnesota"),
              ("montreal", "pwhl_montreal"), ("victoire", "pwhl_montreal"), ("new york", "pwhl_newyork"), ("sirens", "pwhl_newyork"),
              ("ottawa", "pwhl_ottawa"), ("charge", "pwhl_ottawa"), ("san jose", "pwhl_sanjose"), ("sea lions", "pwhl_sanjose"),
              ("seattle", "pwhl_seattle"), ("torrent", "pwhl_seattle"), ("toronto", "pwhl_toronto"), ("sceptres", "pwhl_toronto"),
              ("vancouver", "pwhl_vancouver"), ("goldeneyes", "pwhl_vancouver"), ("vegas", "pwhl_vegas"), ("vanguards", "pwhl_vegas")]
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
POSW = {"forward": "F", "forwards": "F", "defender": "D", "defenders": "D", "defence": "D", "defenceman": "D", "defense": "D",
        "defenseman": "D", "blueliner": "D", "goaltender": "G", "goaltenders": "G", "goalie": "G", "netminder": "G"}
LTIR_RE = re.compile(r"long[- ]term injured reserve|\bLTIR\b", re.I)
ACT_RE = re.compile(r"\b(activat\w*|reinstat\w*|returned?|removed)\b[^.]*?\b(from|off)\b[^.]*?(long[- ]term injured reserve|\bLTIR\b)", re.I)
PLACE_RE = re.compile(r"\b(plac\w*|mov\w*|transferr\w*|design\w*|will (begin|start)|to (begin|start)|remains?)\b", re.I)
SEASON_RE = re.compile(r"(unable to|will not|won['’]t|not be able to|not) (compete|play|return|suit up)\b[^.]*\bseason"
                       r"|\bmiss (the )?(rest of the |remainder of the |entire |whole )?(20\d\d[-–]\d\d )?season"
                       r"|season[- ]ending|out for the (rest of the )?season", re.I)
INJ_RE = re.compile(r"\b(upper|lower|full)[- ]body\b|\bconcussion\b|\billness\b", re.I)
RETRO_RE = re.compile(r"retroactive to (?:([A-Z][a-z]+)\.? (\d{1,2})|(\d{1,2}) ([A-Z][a-z]+))", re.I)


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def norm(s):
    s = unicodedata.normalize("NFD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z ]", " ", s.replace("-", " ").replace("’", "").replace("'", "")).split())


def strip_lines(html):
    html = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<!--[\s\S]*?-->", "", html, flags=re.I)
    t = re.sub(r"</(p|li|td|tr|div|h\d)>|<br\s*/?>", "\n", html, flags=re.I)
    t = H.unescape(re.sub(r"<[^>]+>", "", t)).replace("\xa0", " ")
    return [x for x in (" ".join(l.split()) for l in t.split("\n")) if x]


def article_lines(html):
    """The release's own text: from after the "Share" / byline lines to the footer."""
    ls = strip_lines(html)
    i = next((k for k, s in enumerate(ls) if s.startswith("Share:")), -1) + 1
    if i == 0: return []
    if i < len(ls) and ls[i].startswith("by "): i += 1
    j = next((k for k in range(i, len(ls)) if ls[k] in ("Tickets", "Eastern Conference", "Follow Us")), len(ls))
    return ls[i:j]


def list_articles(html):
    """News page -> [(absolute url, team key or None, date ISO)], newest layout order."""
    out, seen = [], set()
    for m in re.finditer(r'href="((?:https://www\.thepwhl\.com)?(/en/(?:teams/([a-z-]+)/)?news/(\d{4})/([a-z]+)/(\d{1,2})/[^"#?]+))"', html):
        url = BASE + m.group(2)
        if url in seen: continue
        seen.add(url)
        mo = MONTHS.get(m.group(5)[:3])
        d = "%s-%02d-%02d" % (m.group(4), mo, int(m.group(6))) if mo else ""
        out.append((url, TEAM_SLUG.get(m.group(3) or ""), d))
    return out


def team_from_text(title, lines):
    t = norm(title + " " + " ".join(lines[:1]))
    hits = [k for w, k in TEAM_WORDS if re.search(r"\b%s\b" % w, t)]
    return hits[0] if hits else None


def to_date(mon, day, ref):
    """'Dec', '13' + reference ISO date -> ISO date in the season around ref."""
    mo = MONTHS.get((mon or "")[:3].lower())
    if not mo: return ""
    ry, rm = int(ref[:4]), int(ref[5:7])
    y = ry - 1 if mo > rm + 6 else ry + 1 if mo < rm - 6 else ry
    try: return datetime.date(y, mo, int(day)).isoformat()
    except ValueError: return ""


def sentences(lines):
    out = []
    for ln in lines:
        out += [s.strip() for s in re.split(r"(?:(?<=[.!?])|(?<=[.!?][”\"]))\s+(?=[A-Z“\"])", ln) if s.strip()]
    return out


def roster_of(pw, key):
    """[(num, first, last, pos)] for a team from PWHL_DATA (lines, scratches and pop-up data)."""
    t = (pw or {}).get(key) or {}
    pos = {str(n): (v or {}).get("pos", "") for n, v in (t.get("p") or {}).items()}
    out, seen = [], set()
    def add(p, dflt):
        if isinstance(p, list) and len(p) >= 3 and isinstance(p[1], str):
            if str(p[0]) in seen: return
            seen.add(str(p[0]))
            ps = pos.get(str(p[0]), "") or dflt
            out.append((p[0], p[1], p[2], "D" if ps in ("D", "LD", "RD") else "G" if ps == "G" else "F" if ps else dflt))
        elif isinstance(p, list):
            for x in p: add(x, dflt)
    add(t.get("F"), "F"); add(t.get("D"), "D"); add(t.get("G"), "G"); add(t.get("S"), "")
    return out


def find_names(seg, roster):
    """Roster players named in a piece of text -> [(index in text, player)] in text order."""
    ns, hits = norm(seg), []
    lastc = {}
    for p in roster: lastc[norm(p[2])] = lastc.get(norm(p[2]), 0) + 1
    for p in roster:
        full, last = norm(p[1] + " " + p[2]), norm(p[2])
        m = re.search(r"\b%s\b" % re.escape(full), ns)
        if not m and lastc[last] == 1 and len(last) > 3:
            m = re.search(r"\b%s\b" % re.escape(last), ns)
        if m: hits.append((m.start(), p))
    hits.sort(key=lambda x: x[0])
    # a last name inside a full name already found is the same player
    out = []
    for h in hits:
        if not any(o[1] is h[1] for o in out): out.append(h)
    return out


def guess_names(seg):
    """Players not in our roster data: '<position> First Last' in the text."""
    out = []
    for m in re.finditer(r"\b(forward|defender|defenceman|defenseman|goaltender|goalie)\s+((?:[A-ZÀ-Ý][\w'’À-ÿ-]+\s){1,2}[A-ZÀ-Ý][\w'’À-ÿ-]+)", seg):
        name = m.group(2).split()
        out.append((None, " ".join(name[:-1]), name[-1], POSW[m.group(1).lower()]))
    return out


def parse_article(lines, title, url, date, key, roster):
    """-> (placed: [entry dicts], activated: [(first, last)])"""
    if not key: return [], []
    text = " ".join(lines)
    if not LTIR_RE.search(text) and not LTIR_RE.search(title or ""): return [], []
    sents = sentences(lines)
    roster = list(roster)
    for g in guess_names(text):
        if not any(norm(g[1] + " " + g[2]) == norm(r[1] + " " + r[2]) for r in roster): roster.append(g)
    placed, acts = {}, []

    def info_for(p, seg, many, others=()):
        last = norm(p[2])
        # other sentences about this player only (not ones that also name another player in the release)
        related = [s for s in sents if re.search(r"\b%s\b" % re.escape(last), norm(s))
                   and not any(re.search(r"\b%s\b" % re.escape(o), norm(s)) for o in others)]
        pool = [seg] + related + ([] if many else sents)
        inj = next((m.group(0) for s in pool for m in [INJ_RE.search(s)] if m), "")
        if not inj and re.search(r"\bevaluation\b", seg): inj = "under evaluation"
        retro = next((m for s in pool for m in [RETRO_RE.search(s)] if m), None)
        since = ""
        if retro:
            since = to_date(retro.group(1) or retro.group(4), retro.group(2) or retro.group(3), date)
        season = any(SEASON_RE.search(s) for s in [seg] + related)
        pos = p[3]
        if not pos:
            m = re.search(r"\b(forward|defender|defenceman|defenseman|goaltender|goalie)\s+[^.]{0,40}?%s" % re.escape(p[2]), text, re.I)
            pos = POSW.get(m.group(1).lower(), "") if m else ""
        return {"key": key, "num": p[0], "first": p[1], "last": p[2], "pos": pos or "F",
                "injury": (inj[:1].upper() + inj[1:].lower().replace("-", " ")) if inj else "Undisclosed",
                "since": since or date, "season": bool(season), "personal": False, "src": url, "_noretro": not since}

    OTHER = re.compile(r"\b(signed|signs?|signing|contract|agreement|acquired|traded|released|claimed|reserve player|pregnan\w*)\b")
    for s in sents:
        if not LTIR_RE.search(s): continue
        names = find_names(s, roster)
        if not names: continue
        ns, act_s, place_s = norm(s), ACT_RE.search(s), PLACE_RE.search(s)
        lasts = [norm(p[2]) for _, p in names]
        for i, (pos_i, p) in enumerate(names):
            prev_end = names[i - 1][0] + len(norm(names[i - 1][1][2])) if i else 0
            pre = ns[max(prev_end, pos_i - 45):pos_i]
            seg = ns[pos_i:names[i + 1][0] if i + 1 < len(names) else len(ns)]
            seg_ltir = re.search(r"long term injured reserve|\bltir\b", seg)
            if act_s and re.search(r"\b(activat|reinstat)\w*", pre + " " + seg):
                acts.append((p[1], p[2])); continue
            if not place_s: continue
            if OTHER.search(pre + " " + seg) and not seg_ltir: continue     # "... and signed defender X to a contract"
            if re.search(r"\b(activat|reinstat)\w*", pre + " " + seg): continue
            placed[norm(p[1] + " " + p[2])] = info_for(p, seg, len(names) > 1, [l for l in lasts if l != norm(p[2])])

    # roster releases: "**Long-term injured reserve" legend, or an "LTIR (3)" heading followed by names
    legend = any(re.match(r"^\*\*\s*long[- ]term injured reserve", l, re.I) for l in lines)
    for i, l in enumerate(lines):
        m = re.match(r"^(.+?)\s*\*\*$", l)
        if legend and m and not m.group(1).startswith("*"):
            hit = find_names(m.group(1), roster)
            if hit:
                p = hit[0][1]
                placed.setdefault(norm(p[1] + " " + p[2]), info_for(p, norm(l), True))
        h = re.match(r"^(LTIR|Long[- ]term injured reserve)\s*\((\d+)\)", l, re.I)
        if h:
            for l2 in lines[i + 1:i + 1 + int(h.group(2))]:
                hit = find_names(l2.rstrip(" *^"), roster)
                if hit:
                    p = hit[0][1]
                    placed.setdefault(norm(p[1] + " " + p[2]), info_for(p, norm(l2), True))
    # placed before the season (or in the season-opening roster releases): the 28 days count from roster compliance
    early = (datetime.date.fromisoformat(SEASON_START) + datetime.timedelta(days=3)).isoformat()
    for e in placed.values():
        if e["since"] < SEASON_START or (e.pop("_noretro", False) and e["since"] <= early):
            e["since"] = SEASON_START
    return list(placed.values()), acts


def game_day(game):
    m = re.search(r"([A-Z][a-z]{2}) (\d{1,2}), (\d{4})\s*$", game or "")
    if not m: return ""
    try: return datetime.date(int(m.group(3)), MONTHS[m.group(1).lower()], int(m.group(2))).isoformat()
    except (KeyError, ValueError): return ""


def dressed(pw, key):
    t = (pw or {}).get(key) or {}
    out = set()
    def add(p):
        if isinstance(p, list) and len(p) >= 3 and isinstance(p[1], str): out.add(norm(p[1] + " " + p[2]))
        elif isinstance(p, list):
            for x in p: add(x)
    add(t.get("F")); add(t.get("D")); add(t.get("G"))
    return out, game_day(t.get("game"))


def status_text(e, today):
    if e.get("personal"): return "LTIR"
    if e.get("season"): return "Out for season"
    elig = (datetime.date.fromisoformat(e["since"]) + datetime.timedelta(days=LTIR_DAYS))
    if elig > today:
        return "LTIR, eligible to return " + elig.strftime("%b ") + str(elig.day)
    return "LTIR, eligible to return"


def inj_table(players, today):
    t = {}
    for e in sorted(players, key=lambda e: (e["key"], e["last"])):
        row = [e["first"], e["last"], e.get("pos") or "F", "Personal reasons" if e.get("personal") else e.get("injury") or "Undisclosed",
               status_text(e, today)]
        if e.get("num") not in (None, ""): row.append(e["num"])
        t.setdefault(e["key"], []).append(row)
    return t


def load():
    try:
        return json.load(open(DATA, encoding="utf-8"))
    except (OSError, ValueError):
        return {"seen": [], "players": []}


def save(d):
    d["seen"] = d.get("seen", [])[-400:]
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")


def pwhl_data(src):
    i = src.find("var PWHL_DATA = ")
    if i < 0: return {}
    obj, _ = json.JSONDecoder().raw_decode(src[i + len("var PWHL_DATA = "):])
    return obj


def scan(d, pw, fetch=get, log=print):
    """Read the news page and any new LTIR releases into d (the json data). Returns True if d changed."""
    changed = False
    seen = set(d.get("seen", []))
    arts = [a for a in list_articles(fetch(NEWS)) if a[0] not in seen]
    arts.sort(key=lambda a: a[2])          # oldest first, so a later mention ("follows the placement of ...") can't replace the real date
    for url, key, date in arts[:MAX_NEW]:
        try:
            html = fetch(url)
        except Exception as e:
            log("PWHL injuries: could not open", url, e); continue
        lines = article_lines(html)
        title = H.unescape((re.search(r'<meta property="og:title" content="([^"]*)"', html) or [None, ""])[1])
        d.setdefault("seen", []).append(url); changed = True
        if not key:
            # league-wide releases: only roster announcements and LTIR moves (game recaps name players of both teams)
            if not re.search(r"\bLTIR\b|INJURED RESERVE|ROSTER", title.upper()): continue
            key = team_from_text(title, lines)
        placed, acts = parse_article(lines, title, url, date, key, roster_of(pw, key))
        for f, l in acts:
            before = len(d["players"])
            d["players"] = [e for e in d["players"] if not (e["key"] == key and norm(e["first"] + " " + e["last"]) == norm(f + " " + l))]
            if len(d["players"]) < before: log("PWHL injuries: activated from LTIR:", key, f, l)
        for e in placed:
            same = [x for x in d["players"] if x["key"] == e["key"] and norm(x["first"] + " " + x["last"]) == norm(e["first"] + " " + e["last"])]
            if same:
                continue                     # already listed (maybe hand-edited); keep that entry
            d["players"].append(e); log("PWHL injuries: placed on LTIR:", key, e["first"], e["last"], e["injury"], e["since"])
    return changed


def clear_dressed(d, pw, log=print):
    keep = []
    for e in d.get("players", []):
        names, day = dressed(pw, e["key"])
        if day and day > e["since"] and norm(e["first"] + " " + e["last"]) in names:
            log("PWHL injuries: back in the lineup:", e["key"], e["first"], e["last"], day); continue
        keep.append(e)
    ch = len(keep) != len(d.get("players", []))
    d["players"] = keep
    return ch


def refresh(src, state, now, update_inj, force=False):
    """Called by update_lineups.py. Returns (src, changed)."""
    day = now.date().isoformat()
    if not force and (not (RUN_HOURS[0] <= now.hour < RUN_HOURS[1]) or state.get("inj:pwhl:day") == day):
        return src, False
    pw = pwhl_data(src)
    d = load()
    ch = False
    try:
        ch = scan(d, pw)
    except Exception as e:
        print("PWHL injuries: news page failed:", e)
    ch = clear_dressed(d, pw) or ch
    state["inj:pwhl:day"] = day
    if ch: save(d)
    today = now.date()
    asof = today.strftime("%B ") + str(today.day) + today.strftime(", %Y")
    return update_inj(src, "pwhl", asof, inj_table(d.get("players", []), today), NEWS)


if __name__ == "__main__":
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    d = load(); pw = pwhl_data(src)
    if "--dry" in sys.argv:
        d["seen"] = []
        scan(d, pw); clear_dressed(d, pw)
        print(json.dumps(inj_table(d["players"], datetime.date.today()), ensure_ascii=False, indent=1))
