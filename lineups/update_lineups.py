#!/usr/bin/env python3
"""Automatic lineup updates for Top Six Hockey (OHL, WHL, QMJHL).

Each run:
  1. Reads the league schedule (HockeyTech feed) and saves tomorrow's puck-drop
     times to lineups/schedule.json so the next day's checks are anticipated.
  2. For every game today whose start time is within 2 hours (LEAD_MIN),
     fetches each team's official lineup PDF. When it exists, rewrites that
     team's entry in index.html (L object) and its captains (CAP object).
  3. Flips "Tonight" to "Last game" once a game is final.
Run it often (every 10 min); it does nothing unless a game is due.
"""
import datetime, json, os, re, subprocess, sys, tempfile, urllib.request
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/Toronto")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.html")
SCHED = os.path.join(ROOT, "lineups", "schedule.json")
STATE = os.path.join(ROOT, "lineups", "state.json")
SHORT_WAIT_MIN = 10      # a short lineup (under 11 F or 5 D) unchanged this long is posted as is
CAPS_FILE = os.path.join(ROOT, "lineups", "captains.json")   # manual captain overrides (see merge_caps)
XQUEUE = os.path.join(ROOT, "lineups", "x_queue.json")   # lineups waiting to be posted to X (see post_to_x.py)
KEY = "f1aa699db3d81487"
FEED = "https://lscluster.hockeytech.com/feed/index.php"
UA = {"User-Agent": "Mozilla/5.0 (TopSixHockey lineup bot)"}
LEAD_MIN = 120     # start checking this many minutes before puck drop (cards are usually posted about 2 hours ahead)
GIVE_UP_H = 6      # stop trying this many hours after puck drop

LEAGUES = {
    "ohl": {"client": "ohl", "season": 88, "label": "OHL", "league_id": 1, "keys": None, "what": "sheet",
            "pdf": "https://cluster.leaguestat.com/game-lineups/ohl/{gid}/{code}_{date}.pdf",
            # the league also makes one sheet per game with both teams (VIS page, HOM page): used when a team's own sheet is missing or unreadable
            "alt_pdf": "https://cluster.leaguestat.com/game-lineups/ohl/{gid}/{vis}@{loc}_{date}.pdf"},
    "qmjhl": {"client": "lhjmq", "season": 214, "label": "QMJHL", "league_id": 3, "keys": None, "what": "card", "combined": True,
              "pdf": "https://cluster.leaguestat.com/game-lineups/lhjmq/{gid}/{vis}@{loc}_{date}.pdf"},
    "whl": {"client": "whl", "season": 295, "label": "WHL", "league_id": 2, "keys": None, "what": "card",
            "pdf": "https://cluster.leaguestat.com/game-lineups/whl/{gid}/{code}_{date}.pdf"},
}
# team-name keyword -> key used in index.html (L / CAP)
WHL_KEYS = {
 "Brandon": "whl_brandon", "Calgary": "whl_calgary", "Edmonton": "whl_edmonton", "Everett": "whl_everett",
 "Kamloops": "whl_kamloops", "Kelowna": "whl_kelowna", "Lethbridge": "whl_lethbridge",
 "Medicine Hat": "whl_medhat", "Moose Jaw": "whl_moosejaw", "Penticton": "whl_penticton",
 "Portland": "whl_portland", "Prince Albert": "whl_pa", "Prince George": "whl_pg",
 "Red Deer": "whl_reddeer", "Regina": "whl_regina", "Saskatoon": "whl_saskatoon",
 "Seattle": "whl_seattle", "Spokane": "whl_spokane", "Swift Current": "whl_swift",
 "Tri-City": "whl_tricity", "Vancouver": "whl_vancouver", "Victoria": "whl_victoria",
 "Wenatchee": "whl_wenatchee",
}
QMJHL_KEYS = {
 "Baie-Comeau": "qmjhl_baiecomeau", "Blainville": "qmjhl_blainville", "Cape Breton": "qmjhl_capbreton",
 "Charlottetown": "qmjhl_charlottetown", "Chicoutimi": "qmjhl_chicoutimi", "Drummondville": "qmjhl_drummondville",
 "Gatineau": "qmjhl_gatineau", "Halifax": "qmjhl_halifax", "Moncton": "qmjhl_moncton",
 "Newfoundland": "qmjhl_newfoundland", "Québec": "qmjhl_quebec", "Quebec": "qmjhl_quebec",
 "Rimouski": "qmjhl_rimouski", "Rouyn": "qmjhl_rouyn", "Saint John": "qmjhl_saintjohn",
 "Shawinigan": "qmjhl_shawinigan", "Sherbrooke": "qmjhl_sherbrooke", "Val-d": "qmjhl_valdor",
 "Victoriaville": "qmjhl_victoriaville",
}
OHL_KEYS = {
 "Barrie": "barrie", "Brampton": "brampton", "Erie": "erie", "Flint": "flint",
 "Guelph": "guelph", "Hamilton": "hamilton", "Kingston": "kingston",
 "Kitchener": "kitchener", "London": "london", "Niagara": "niagara",
 "North Bay": "northbay", "Oshawa": "oshawa", "Ottawa": "ottawa",
 "Owen Sound": "owensound", "Peterborough": "peterborough", "Saginaw": "saginaw",
 "Sarnia": "sarnia", "Sault": "soo", "Soo": "soo", "Sudbury": "sudbury", "Windsor": "windsor",
 "Brantford": "hamilton",
}

def get(url, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        b = r.read()
    return b if binary else b.decode("utf-8", "replace")

def feed(client, view, **kw):
    q = "&".join(f"{k}={v}" for k, v in kw.items())
    t = get(f"{FEED}?feed=modulekit&view={view}&key={KEY}&client_code={client}&lang=en&fmt=json&{q}").strip()
    if t.startswith("("): t = t[1:-1]
    return json.loads(t)["SiteKit"]

def flatten_roster(o, out):
    """The roster can come back as a flat list of players or with lists nested inside lists/dicts."""
    if isinstance(o, list):
        for x in o:
            flatten_roster(x, out)
    elif isinstance(o, dict):
        if "tp_jersey_number" in o:
            out.append(o)
        else:
            for v in o.values():
                flatten_roster(v, out)

def team_key(name, lg="ohl"):
    for k, v in {"whl": WHL_KEYS, "qmjhl": QMJHL_KEYS}.get(lg, OHL_KEYS).items():
        if k in name: return v
    return None

# ---------------------------------------------------------------- PDF parsing
ROW = re.compile(r"^\s*\d+\s+(\d+)\s+(?:(X)\s+|\?\s+)?(G|LD|RD|LW|RW|C|D)\s+(.+?)\s*$")   # X = starter, ? = substitute player

def parse_card(text):
    """-> dict(players={num:(first,last,pos,starter,mark)}, F=[[lw,c,rw]..], D=[[ld,rd]..])"""
    players, order, subs = {}, [], set()
    lines = text.splitlines()
    split = next((i for i, l in enumerate(lines) if "LINEUP PAIRINGS" in l), len(lines))
    for l in lines[:split]:
        m = ROW.match(l)
        if not m: continue
        num, x, pos, nm = int(m.group(1)), bool(m.group(2)), m.group(3), m.group(4)
        if re.match(r"^\s*\d+\s+\d+\s+\?\s", l): subs.add(num)      # "?" = substitute listed on the sheet, not dressed
        mark = None
        mm = re.search(r"\((C|A)\)", nm)
        if mm: mark = mm.group(1)
        nm = re.sub(r"\s*\([^)]*\)", "", nm).strip()
        nm = re.split(r"\s{2,}", nm)[0].strip()
        last, _, first = nm.partition(",")
        players[num] = (first.strip(), last.strip(), pos, x, mark)
        order.append(num)
    F, D = [], []
    hdr_f = hdr_d = None
    mode, last = "F", 0
    for l in lines[split:]:
        if re.search(r"\bLW\b.*\bC\b.*\bRW\b", l):
            hdr_f = [l.index("LW"), re.search(r"\bC\b", l).start(), l.index("RW")]; mode = "F"; last = 0; continue
        if re.search(r"\b[LR]D\b", l) and not re.search(r"\b[LR]W\b", l):
            # the defence header; pdftotext sometimes splits "LD" and "RD" onto separate lines, so a missing
            # one takes the forward table's column (LD sits under LW, RD under C)
            ld = l.index("LD") if re.search(r"\bLD\b", l) else None
            rd = l.index("RD") if re.search(r"\bRD\b", l) else None
            base = hdr_d or (hdr_f[:2] if hdr_f else None)
            if ld is not None and rd is not None: hdr_d = [ld, rd]
            elif base: hdr_d = [ld if ld is not None else base[0], rd if rd is not None else base[1]]
            mode = "D"; last = 0; continue
        m = re.match(r"^(\s*)(\d)\b(.*)$", l)
        if not m: continue
        k = int(m.group(2))
        if mode == "F" and F and k <= last:
            # the row numbers started over without a defence header being seen: this is the defence table
            mode = "D"; hdr_d = hdr_d or (hdr_f[:2] if hdr_f else None)
        last = k
        rest, off = m.group(3), len(m.group(1)) + 1
        nums = [(off + mm.start(), int(mm.group())) for mm in re.finditer(r"\d+", rest)]
        if not nums: continue
        hdr = hdr_f if mode == "F" else hdr_d
        if hdr is None: continue
        row = [None] * len(hdr)
        for pos_, n in nums:
            j = min(range(len(hdr)), key=lambda k: abs(hdr[k] - pos_))
            row[j] = n
        (F if mode == "F" else D).append(row)
    return {"players": players, "order": order, "F": F, "D": D, "subs": subs}

def goalie_gp(src, key, n):
    """Games played by goalie #n of a team, read from that team's player pop-up data in index.html (0 if unknown)."""
    try:
        m = re.search(r'"%s":\{"\d+":\{"pos"' % re.escape(key), src)
        seg = src[m.start():m.start() + 80000]
        mm = re.search(r'"%d":\{"pos":"G"[^{}]*?"st":\[(\d+)' % n, seg)
        return int(mm.group(1)) if mm else 0
    except Exception:
        return 0

def build_entry(card, roster_prev=None):
    subs = card.get("subs", set())          # "?" on the sheet = substitute who is not in the lineup
    # ...unless the card puts him in a regular spot (forward lines 1-4, defence pairs 1-3): then he is dressed (Spokane, Dec 31:
    # sub Owen Martin centred the top line). A sub only in the extra rows (a 5th forward line, a 4th pair) stays a scratch.
    core = {n for row in card["F"][:4] + card["D"][:3] for n in row if n is not None}
    subs = {n for n in subs if n not in core}
    P = {n: v for n, v in card["players"].items() if n not in subs}
    def nm(n): return [n, P[n][0], P[n][1]]
    used = set()
    F = []
    for row in card["F"]:
        got = [r for r in row if r is not None and r in P]
        if not got: continue
        used.update(got)
        if len(got) == 3: F.append([nm(n) for n in row])
        elif len(got) == 2: F.append(["h"] + [nm(n) for n in row if n in P] + ["h"])
        else: F.append([nm(n) if n in P and n is not None else None for n in row])
    D = []
    for row in card["D"]:
        got = [r for r in row if r is not None and r in P]
        if not got: continue
        used.update(got)
        D.append([nm(n) for n in row if n is not None and n in P])
    # dressed skaters missing from the pairings table
    left = [n for n in card["order"] if n in P and P[n][2] != "G" and n not in used]
    left = [n for n in left if n not in subs]
    lf = [n for n in left if P[n][2] not in ("LD", "RD", "D")]
    ld = [n for n in left if P[n][2] in ("LD", "RD", "D")]
    del F[4:]                                # a lineup never has more than 12 forwards (7 defence is allowed)
    nfw = sum(1 for r in F for p in r if p and p != "h")
    lf = lf[:max(0, 12 - nfw)]
    for i in range(0, len(lf), 3):
        grp = lf[i:i+3]
        F.append([nm(n) for n in grp] if len(grp) == 3 else (["h"] + [nm(n) for n in grp] + ["h"] if len(grp) == 2 else [None, None, nm(grp[0])]))
    for n in ld: D.append([nm(n)])
    used.update(left)
    gs = list(dict.fromkeys(n for n in card["order"] if n in P and P[n][2] == "G"))   # a goalie the card lists twice counts once (Shawinigan, Dec 31)
    gs.sort(key=lambda n: (not P[n][3]))
    G = [nm(n) for n in gs]
    caps = {str(n): P[n][4] for n in P if P[n][4]}
    return {"F": F, "D": D, "G": G}, caps, set(P)

# ------------------------------------------------- QMJHL combined game sheet
def parse_qmjhl(text):
    """The QMJHL posts one PDF per game with both rosters. -> {"vis": card, "loc": card}"""
    lines = text.splitlines()
    idx = {k: next((i for i, l in enumerate(lines) if l.strip() == k), None) for k in ("VIS", "LOC")}
    end = next((i for i, l in enumerate(lines) if "OFFICIELS SUR GLACE" in l), len(lines))
    out = {}
    for key, name in (("VIS", "vis"), ("LOC", "loc")):
        a = idx[key]
        if a is None: continue
        b = min([i for i in (idx["LOC"] if key == "VIS" else None, end) if i is not None and i > a] or [len(lines)])
        sec = lines[a:b]
        tc = next((l.index("Trio / Line 1") for l in sec if "Trio / Line 1" in l), None)
        if tc is None: continue
        players, order, goalies = {}, [], []
        F, D = [], []
        hdr_f = hdr_d = None
        mode = None
        right_txt = []
        for l in sec:
            left, right = l[:tc - 1], l[tc - 1:]
            m = re.match(r"^\s*(GB|GK|\d{1,2})\s+(\d{1,2})\s+(.+?)\s*$", left)
            if m:
                chunks = re.split(r"\s{2,}", m.group(3).strip())
                last, _, first = chunks[0].partition(",")
                toks = " ".join(chunks[1:]).split()
                mark = "C" if "C" in toks else ("A" if "A" in toks else None)
                n = int(m.group(2))
                players[n] = [first.strip(), last.strip(), "G" if m.group(1) in ("GB", "GK") else "S", False, mark]
                order.append(n)
            if re.search(r"AG / LW", l):
                hdr_f = [l.index("AG / LW"), re.search(r"\sC\s", l[l.index("AG / LW"):]).start() + l.index("AG / LW") + 1, l.index("AD / RW")]; mode = "F"
            elif re.search(r"DG / LD", l):
                hdr_d = [l.index("DG / LD"), l.index("DD / RD")]; mode = "D"
            mm = re.search(r"(Trio / Line \d|Def \d)(.*)$", right) if mode else None
            if mm:
                kind = mm.group(1)
                rest = re.sub(r"#\s*\d+.*$", "", mm.group(2))
                base = right.index(kind) + len(kind) + (tc - 1)
                nums = [(base + x.start(), int(x.group())) for x in re.finditer(r"\d+", rest)]
                hdr = hdr_f if kind.startswith("Trio") else hdr_d
                if nums and hdr:
                    row = [None] * len(hdr)
                    for pos_, n in nums:
                        row[min(range(len(hdr)), key=lambda k: abs(hdr[k] - pos_))] = n
                    (F if kind.startswith("Trio") else D).append(row)
            right_txt.append(right)
        rt = "\n".join(right_txt)
        cut = min([rt.find(k) for k in ("Retrait du 19e", "Scratches") if rt.find(k) >= 0] or [len(rt)])
        head, tail = rt[:cut], rt[cut:]
        starter = re.search(r"Partant[^#]*#\s*(\d+)", head, re.S)
        if starter and int(starter.group(1)) in players: players[int(starter.group(1))][3] = True
        scratch = [int(x) for x in re.findall(r"#(\d+)\s+\D", tail)]
        sick = {int(m.group(1)) for m in re.finditer(r"#(\d+)\s+[^#(]*?\(\s*B\s*/\s*I\s*\)", tail)}
        # suspended scratches: "(S / S)" (suspendu / suspended) or any tag spelling out SUSP
        sus = {int(m.group(1)) for m in re.finditer(r"#(\d+)\s+[^#(]*?\(\s*(?:S\s*/\s*S|SUSP[^)]*|[^)]*/\s*SUSP[^)]*)\s*\)", tail, re.I)}
        lined = {n for row in F + D for n in row if n is not None}
        # a goalie listed under Scratches is not dressed: leave him out of the goalies and show him as a scratch
        scr = set(scratch)
        gk = [n for n in order if players[n][2] == "G" and n not in scr]
        keep = [n for n in order if n in lined or n in gk]
        S = [[n, players[n][0], players[n][1]] + (["I"] if n in sick else ["U"] if n in sus else []) for n in dict.fromkeys(scratch)
             if n in players and n not in keep]
        card = {"players": {n: tuple(players[n]) for n in keep}, "order": keep, "F": F, "D": D, "scratch": S}
        out[name] = card
    return out

# ------------------------------------------------- OHL combined game sheet (both teams, one page each)
def parse_ohl_sheet(text):
    """The OHL's league-made sheet KGN@OSH_<date>.pdf holds both rosters, one page per team (VIS first, HOM second).
    -> {"vis": card, "loc": card}, cards shaped like parse_card's"""
    pages = [p for p in text.split("\f") if p.strip()]
    out = {}
    for i, pg in enumerate(pages[:2]):
        head = "\n".join(pg.splitlines()[:6])
        side = "vis" if re.search(r"\bVIS", head) else "loc" if re.search(r"\bHOM", head) else ("vis", "loc")[i]
        lines = pg.splitlines()
        players, order, F, D = {}, [], [], []
        hdr_f = hdr_d = None
        for l in lines:
            m = re.match(r"^\s*(GB|GK|\d{1,2})\s+(\d{1,2})\s+([^,\d#][^,]*?),\s*(.+?)(?:\s{2,}(.*))?\s*$", l)
            if m and not re.search(r"\bLine \d|\bDef \d", m.group(4)):
                rest = (m.group(5) or "").strip()
                mk = re.match(r"^(A|C)\b", rest)
                n = int(m.group(2))
                players[n] = [m.group(4).strip(), m.group(3).strip(), "G" if m.group(1) in ("GB", "GK") else "S", False, mk.group(1) if mk else None]
                order.append(n)
            if re.search(r"\bLW\b", l) and re.search(r"\bRW\b", l):
                hdr_f = [l.index("LW"), re.search(r"\sC\s", l[l.index("LW"):]).start() + l.index("LW") + 1 if re.search(r"\sC\s", l[l.index("LW"):]) else l.index("LW") + 8, l.index("RW")]
            if re.search(r"\bLD\b", l) and re.search(r"\bRD\b", l):
                hdr_d = [l.index("LD"), l.index("RD")]
            mm = re.search(r"\b(Line \d|Def \d)\b(.*)$", l)
            if mm:
                kind = mm.group(1)
                hdr = hdr_f if kind.startswith("Line") else hdr_d
                rest = re.split(r"\b(?:Starting|Substitute)\b", mm.group(2))[0]
                rest = re.sub(r"#\s*\d+.*$", "", rest)
                base = mm.start(2)
                nums = [(base + x.start(), int(x.group())) for x in re.finditer(r"\d+", rest)]
                if nums and hdr:
                    row = [None] * len(hdr)
                    for pos_, n in nums:
                        row[min(range(len(hdr)), key=lambda k: abs(hdr[k] - pos_))] = n
                    (F if kind.startswith("Line") else D).append(row)
        st = re.search(r"Starting[^#]*#\s*(\d+)", pg, re.S)
        if st and int(st.group(1)) in players: players[int(st.group(1))][3] = True
        tail = pg[pg.find("Scratches"):] if "Scratches" in pg else ""
        tail = tail.split("Hockey Staff")[0]
        scratch = [[int(a), c.strip(), b.strip()] for a, b, c in re.findall(r"#(\d+)\s+([^,#\n]+?),\s*(.+?)(?=\s{2,}|\n|$)", tail)]
        snums = {s[0] for s in scratch}
        lined = {n for row in F + D for n in row if n is not None}
        keep = [n for n in order if (n in lined or players[n][2] == "G") and n not in snums]
        out[side] = {"players": {n: tuple(players[n]) for n in keep}, "order": keep, "F": F, "D": D, "scratch": scratch}
    return out

def js(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"))

def emit(game, updated, note, ent, S):
    def row(r):
        return "[" + ",".join(js(x) for x in r) + "]"
    f = ",\n   ".join(row(r) for r in ent["F"])
    d = ",".join(row(r) for r in ent["D"])
    return (f'  game: {js(game)}, updated: {js(updated)},\n  note: {js(note)},\n'
            f'  F: [\n   {f}\n  ],\n  D: [{d}],\n  G: {js(ent["G"])},\n  S: {js(S)}\n')

def find_block(src, key):
    m = re.search(r"^ %s: \{\n" % re.escape(key), src, re.M)
    if not m: return None
    # end = first "\n }" at column 1 after start
    e = re.compile(r"^ \},?\n", re.M).search(src, m.end())
    return m.end(), e.start()

def set_game_text(src, key, text=None, prefix=None):
    b = find_block(src, key)
    if not b: return src
    blk = src[b[0]:b[1]]
    if text is not None:
        blk = re.sub(r'game: "[^"]*"', lambda m: "game: " + js(text), blk, 1)
    elif prefix:
        pat = r'game: "(Tonight|Today):' if prefix in ("Today", "Tonight") else r'game: "(Tonight|Today|Last game):'
        blk = re.sub(pat, 'game: "%s:' % prefix, blk, 1)
    return src[:b[0]] + blk + src[b[1]:]

def merge_caps(prev, caps, dressed, roster, official=None):
    """Captain letters for one team after a new game card.
    - Dressed players get the letter shown on the card.
    - A player who had a C or A before, didn't dress, and is still on the roster keeps it, so injured or
      scratched captains stay labelled. roster=None means the roster is unknown, so they all keep it.
    - While a sticky captain is out, a dressed player wearing the C (a fill-in) is shown with an A.
      Co-captains who were already C stay C.
    - Sticky assistants are kept only while the team shows fewer than 3 A's.
    - Overrides from lineups/captains.json always win: {"number": "C" | "A" | ""} ("" = no letter)."""
    num = lambda x: int(x) if str(x).isdigit() else 0
    prev = {str(k): v for k, v in (prev or {}).items()}
    out = {str(k): v for k, v in (caps or {}).items()}
    dressed = {str(n) for n in dressed}
    roster = None if roster is None else {str(n) for n in roster}
    keep = {n: l for n, l in prev.items() if n not in dressed and (roster is None or n in roster)}
    if any(l == "C" for l in keep.values()):
        for n in [n for n, l in out.items() if l == "C" and prev.get(n) != "C"]:
            out[n] = "A"
        for n, l in keep.items():
            if l == "C": out[n] = "C"
    for n in sorted(keep, key=num):
        if keep[n] == "A" and sum(1 for v in out.values() if v == "A") < 3:
            out[n] = "A"
    for n, l in (official or {}).items():
        n = str(n)
        if not l:
            out.pop(n, None); continue
        if roster is not None and n not in roster and n not in dressed: continue
        if l == "C":
            for m in [m for m, v in out.items() if v == "C" and m != n]: out[m] = "A"
        out[n] = l
    return {n: out[n] for n in sorted(out, key=num)}

def pl_numbers(src, key):
    """Jersey numbers in a team's player pop-up data (PL) in index.html, or None if not found."""
    try:
        m = re.search(r'"%s":(\{"\d+":\{"pos")' % re.escape(key), src)
        obj, _ = json.JSONDecoder().raw_decode(src[m.start(1):])
        return {int(n) for n in obj if str(n).isdigit()}
    except Exception:
        return None

def load_cap_overrides():
    try:
        return json.load(open(CAPS_FILE, encoding="utf-8")).get("overrides", {})
    except Exception:
        return {}

def update_cap(src, key, caps, dressed=None, roster=None):
    """Write a team's captains into CAP. dressed = jersey numbers on the card, roster = numbers still on the team
    (None if unknown). Captains who did not dress keep their letter (see merge_caps)."""
    i = src.index("var CAP = ") + len("var CAP = ")
    obj, end = json.JSONDecoder().raw_decode(src[i:])
    obj[key] = merge_caps(obj.get(key), caps, caps.keys() if dressed is None else dressed, roster,
                          load_cap_overrides().get(key))
    return src[:i] + js(obj) + src[i + end:]

# ------------------------------------------------------------ injury reports
INJ_URL = {"ohl": "https://chl.ca/ohl/ohl-weekly-report/", "whl": "https://chl.ca/whl/whl-weekly-report/"}
INJ_EVERY_H = 23    # re-read the weekly reports once a day (23h so the time of day does not drift later)

MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                       "September", "October", "November", "December"], 1)}

def susp_date(txt, asof):
    """'Eligible to return on December 4th' + report date -> '2026-12-04' ('' when TBD / unreadable)."""
    m = re.search(r"([A-Z][a-z]+)\s+(\d{1,2})", txt or "")
    a = re.search(r"([A-Z][a-z]+) \d{1,2}, (\d{4})", asof or "")
    if not (m and a and m.group(1) in MONTHS and a.group(1) in MONTHS): return ""
    y = int(a.group(2)) + (1 if MONTHS[m.group(1)] < MONTHS[a.group(1)] - 6 else 0)
    try: return datetime.date(y, MONTHS[m.group(1)], int(m.group(2))).isoformat()
    except ValueError: return ""

def parse_injuries_html(html, lg="ohl", susp=None):
    """OHL weekly-report page -> (as-of text, {team key: [[first,last,pos,injury,status],..]}).
    Day-to-day players are included (their status says so).
    Suspensions go into `susp` (if given): {team key: [[first,last,pos,detail,return date ISO or ""],..]}."""
    import html as H
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    m = re.search(r"As of ([A-Za-z]+ \d{1,2}, \d{4})", html)
    if not m: return "", {}
    t = re.sub(r"</(li|p|h\d|div|ul)>|<br\s*/?>", "\n", html[m.start():], flags=re.I)
    t = H.unescape(re.sub(r"<[^>]+>", "", t)).replace("\xa0", " ")
    out, key, in_inj, in_sus = {}, None, False, False
    for ln in (x.strip() for x in t.splitlines()):
        if not ln: continue
        if ln.lower().startswith("recent news") or ln.startswith("HEADLINES"): break
        if re.match(r"^[A-Za-z ]+:$", ln):
            in_inj = ln.lower() == "injuries:"; in_sus = ln.lower() in ("suspensions:", "suspension:"); continue
        if " – " not in ln:
            k = team_key(ln, lg)
            if k: key, in_inj, in_sus = k, False, False
            continue
        if key and in_sus and susp is not None:
            f = [x.strip() for x in re.split(r"\s+[–-]\s+", ln.lstrip("*").strip())]
            if len(f) >= 2:
                first, _, last = f[0].partition(" ")
                det = (f[-1] if len(f) >= 4 else "").replace("Eligible to return on", "Eligible to return").strip()
                det = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", det)
                if re.search(r"\bTBD\b", det): det = "Return date TBD"
                susp.setdefault(key, []).append([first, last, f[1], det or "Suspended", susp_date(det, m.group(1))])
            continue
        if not (key and in_inj): continue
        f = [x.strip() for x in re.split(r"\s+[–-]\s+", ln.lstrip("*").strip())]
        if len(f) < 5: continue
        status = " – ".join(f[4:])
        first, _, last = f[0].partition(" ")
        out.setdefault(key, []).append([first, last, f[1], f[3], status])
    return m.group(1), out

WHL_SECTION = re.compile(r"^\s*(?:(\S.*?)\s{2,})?(Injuries|Injury|Returns?|Deletions?|Additions?|Suspensions?|Changes?)\s+(#.*)?$")
WHL_ROW = re.compile(r"#(\S+)\s+(.+?),\s*(G|D|F|C|LW|RW),\s*([^,]+),\s*([A-Za-z\- ]+?)\s*$")

WHL_SUS_ROW = re.compile(r"#(\S+)\s+(.+?),\s*(G|D|F|C|LW|RW)\b\s*,?\s*(.*?)\s*$")

def parse_injuries_whl(text, susp=None):
    """WHL weekly-report PDF text -> (as-of text, {team key: [[first,last,pos,injury,status,num],..]}).
    Suspensions go into `susp` (if given): {team key: [[first,last,pos,detail,"",num],..]}."""
    m = re.search(r"([A-Z][a-z]+ \d{1,2}, \d{4})", text)
    asof = m.group(1) if m else ""
    out, key, in_inj, in_sus = {}, None, False, False
    for ln in text.splitlines():
        if not ln.strip() or "WHL Weekly Report" in ln: continue
        sec = WHL_SECTION.match(ln)
        if sec:
            if sec.group(1):
                k = team_key(sec.group(1), "whl")
                if k: key = k
            in_inj = sec.group(2) in ("Injuries", "Injury")
            in_sus = sec.group(2) in ("Suspension", "Suspensions")
            body = sec.group(3)
        else:
            if ln[:1] != " ":                       # a new team's name column
                k = team_key(re.split(r"\s{2,}", ln.strip())[0], "whl")
                if k: key, in_inj, in_sus = k, False, False
            body = ln
        if key and in_sus and body and susp is not None:
            r = WHL_SUS_ROW.search(body)
            if r:
                first, _, last = r.group(2).partition(" ")
                det = r.group(4).strip(" ,")
                susp.setdefault(key, []).append([first, last, r.group(3), (det[:1].upper() + det[1:]) if det else "Suspended", "",
                                                 int(r.group(1)) if r.group(1).isdigit() else None])
            continue
        if not (key and in_inj and body): continue
        r = WHL_ROW.search(body)
        if not r: continue
        status = r.group(5).strip().lower()
        first, _, last = r.group(2).partition(" ")
        num = int(r.group(1)) if r.group(1).isdigit() else None
        out.setdefault(key, []).append([first, last, r.group(3), r.group(4).strip().capitalize(), "-".join("to" if w == "to" else w.capitalize() for w in status.split("-")), num])
    return asof, out

def load_injuries(lg, susp=None):
    url = INJ_URL[lg]
    if lg == "ohl":
        return parse_injuries_html(get(url), lg, susp) + (url,)
    page = get(url)
    m = re.search(r'href="(https://media\.chl\.ca/[^"]*Weekly-Report[^"]*\.pdf)"', page)
    if not m: return "", {}, url
    text = pdf_text(m.group(1))
    if not text: return "", {}, url
    return parse_injuries_whl(text, susp) + (m.group(1),)

def update_inj(src, lg, asof, data, url):
    i = src.index("var INJ = ") + len("var INJ = ")
    obj, end = json.JSONDecoder().raw_decode(src[i:])
    new = {"asof": asof, "url": url, "t": data}
    if obj.get(lg.upper()) == new: return src, False
    obj[lg.upper()] = new
    return src[:i] + js(obj) + src[i + end:], True

def update_susp(src, lg, asof, data, url):
    """Suspensions from the same weekly report -> var SUSP in index.html (the site hides them once the return date arrives)."""
    if "var SUSP = " not in src: return src, False
    i = src.index("var SUSP = ") + len("var SUSP = ")
    obj, end = json.JSONDecoder().raw_decode(src[i:])
    new = {"asof": asof, "url": url, "t": data}
    if obj.get(lg.upper()) == new: return src, False
    obj[lg.upper()] = new
    return src[:i] + js(obj) + src[i + end:], True

def refresh_injuries(src, state, now):
    changed = False
    for lg in INJ_URL:
        k = "inj:" + lg
        if now.timestamp() - state.get(k, 0) < INJ_EVERY_H * 3600 and (lg != "ohl" or state.get("susp:" + lg)): continue
        susp = {}
        try:
            asof, data, url = load_injuries(lg, susp)
        except Exception as e:
            print("injury report fetch failed:", lg, e); continue
        if not data:
            print("injury report not parsed:", lg); continue
        state[k] = now.timestamp(); state["susp:" + lg] = True
        src, ch = update_inj(src, lg, asof, data, url)
        if ch: print("injuries updated:", lg, asof); changed = True
        if lg == "ohl":                # WHL suspensions come from chl.ca/whl/discipline/ (whl_discipline below)
            src, ch = update_susp(src, lg, asof, susp, url)
            if ch: print("suspensions updated:", lg, asof, sum(len(v) for v in susp.values())); changed = True
    try:
        import pwhl_injuries          # PWHL: LTIR moves from thepwhl.com news releases (lineups/pwhl_injuries.json)
        src, ch = pwhl_injuries.refresh(src, state, now, update_inj)
        if ch: print("injuries updated: pwhl"); changed = True
    except Exception as e:
        print("PWHL injuries failed:", e)
    return src, changed

# ------------------------------------------------- WHL suspensions (discipline page)
WHL_DISC_URL = "https://chl.ca/whl/discipline/"
DISC_EVERY_H = 2
NUMW = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
        "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20}

def parse_whl_discipline(html):
    """chl.ca/whl/discipline/ table -> [{date, name, key, games, desc}] for player game suspensions (no fines, no pre-season-only)."""
    import html as H
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I):
        tds = [re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", "", td)).replace("\xa0", " ")).strip()
               for td in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S | re.I)]
        if len(tds) < 5: continue
        d, name, team, desc = tds[0], tds[1], tds[3], tds[4]
        m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})$", d)
        g = re.match(r"(\w+)\s+games?\b", desc, re.I)
        if not (m and name and g): continue
        n = int(g.group(1)) if g.group(1).isdigit() else NUMW.get(g.group(1).lower())
        if not n: continue
        if re.search(r"pre-?season", desc, re.I) and not re.search(r"regular season", desc, re.I): continue
        key = team_key(team.replace("Tri-Cities", "Tri-City"), "whl")
        if not key: continue
        try: iso = datetime.date(int(m.group(3)), int(m.group(1)), int(m.group(2))).isoformat()
        except ValueError: continue
        rows.append({"date": iso, "name": name, "key": key, "games": n, "desc": desc})
    return rows

QMJHL_DISC_URL = "https://chl.ca/lhjmq/en/suspension-and-fines-2026-27/"

def parse_qmjhl_discipline(html):
    """QMJHL suspensions & fines table -> [{date, after, name, key, games, desc}] (fines without games are skipped).
    The date there is the game the incident happened in, so a game counts as 'back' only from the next day on."""
    import html as H
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I):
        cell = {}
        for lab, td in re.findall(r'<td[^>]*data-label="([^"]*)"[^>]*>(.*?)</td>', tr, re.S | re.I):
            cell[H.unescape(lab)] = re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", td)).replace("\xa0", " ")).strip()
        get_ = lambda part: next((v for k, v in cell.items() if part in k), "")
        d, team, name, n = get_("Game date"), get_("Team involved"), get_("Name of the player"), get_("games suspended")
        desc = get_("Wording of the decision")
        m = re.match(r"(\d{4})/(\d{1,2})/(\d{1,2})$", d)
        if not (m and name and n.isdigit() and int(n) > 0): continue
        key = team_key(team, "qmjhl")
        if not key: continue
        try: gd = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError: continue
        k = int(n)
        rows.append({"date": gd.isoformat(), "after": (gd + datetime.timedelta(days=1)).isoformat(), "name": name, "key": key,
                     "games": k, "desc": f"{'One game' if k == 1 else str(k) + ' games'}" + (f" ({desc.rstrip('.')})" if desc else "")})
    return rows

USHL_DISC_URL = "https://ushl.com/sports/2022/9/1/susptran.aspx"
USHL_KEYS = {"Cedar Rapids": ["ushl_cedarrapids"], "Chicago": ["ushl_chicago"], "Des Moines": ["ushl_desmoines"],
             "Dubuque": ["ushl_dubuque"], "Fargo": ["ushl_fargo"], "Green Bay": ["ushl_greenbay"], "Lincoln": ["ushl_lincoln"],
             "Madison": ["ushl_madison"], "Muskegon": ["ushl_muskegon"], "Omaha": ["ushl_omaha"], "Sioux City": ["ushl_siouxcity"],
             "Sioux Falls": ["ushl_siouxfalls"], "Tri-City": ["ushl_tricity"], "Waterloo": ["ushl_waterloo"],
             "Youngstown": ["ushl_youngstown"], "NTDP": ["ushl_usntdp17", "ushl_usntdp18"]}

def parse_ushl_discipline(html):
    """ushl.com suspensions & transactions page -> [{date, after, name, key, games, desc}] from the SUSPENSIONS table.
    Several rows for the same player on the same date are added together. USA NTDP rows go to both NTDP teams."""
    import html as H
    a = html.find("SUSPENSIONS"); b = html.find("TRANSACTIONS", a)
    part = html[a:b if b > a else None] if a >= 0 else ""
    merged = {}
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", part, re.S | re.I):
        tds = [re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", td)).replace("\xa0", " ")).strip()
               for td in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S | re.I)]
        if len(tds) < 5: continue
        d, name, team, inf, n = tds[:5]
        m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{2,4})$", d)
        if not (m and name and n.isdigit() and int(n) > 0): continue
        keys = next((v for k, v in USHL_KEYS.items() if k.lower() in team.lower()), None)
        if not keys: continue
        y = int(m.group(3)); y += 2000 if y < 100 else 0
        try: gd = datetime.date(y, int(m.group(1)), int(m.group(2)))
        except ValueError: continue
        for key in keys:
            r = merged.setdefault((gd, name, key), {"date": gd.isoformat(), "after": (gd + datetime.timedelta(days=1)).isoformat(),
                                                   "name": name, "key": key, "games": 0, "inf": []})
            r["games"] += int(n)
            inf = re.sub(r"\bLeavin\b", "Leaving", inf)
            if inf and inf not in r["inf"]: r["inf"].append(inf)
    rows = []
    for r in merged.values():
        k = r["games"]
        r["desc"] = ("One game" if k == 1 else f"{k} games") + (f" ({', '.join(r.pop('inf'))})" if r["inf"] else "")
        r.pop("inf", None); rows.append(r)
    return rows

def _nrm(x):
    import unicodedata
    return re.sub(r"[^a-z]+", " ", unicodedata.normalize("NFD", x).encode("ascii", "ignore").decode().lower()).strip()

def lineup_info(src, key):
    """-> (date of the lineup's game, set of normalized names who dressed) from the team's block in index.html."""
    if key.startswith("ushl_"):                      # USHL lineups live in var USHL_DATA (one JSON object)
        try:
            i = src.index("var USHL_DATA = ") + len("var USHL_DATA = ")
            e = json.JSONDecoder().raw_decode(src[i:])[0].get(key) or {}
        except Exception:
            return None, set()
        m = re.search(r"·\s*([A-Z][a-z]{2}) (\d{1,2}), (\d{4})\s*$", e.get("game", ""))
        d = None
        if m:
            try: d = datetime.datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%b %d %Y").date()
            except ValueError: d = None
        names = set()
        def walk(x):
            if isinstance(x, list):
                if len(x) >= 3 and isinstance(x[0], int) and isinstance(x[1], str) and isinstance(x[2], str):
                    names.add(_nrm(x[1] + " " + x[2]))
                else:
                    for y in x: walk(y)
        for part in ("F", "D", "G"): walk(e.get(part))
        return d, names
    b = find_block(src, key)
    if not b: return None, set()
    blk = src[b[0]:b[1]]
    m = re.search(r'game: "[^"]*·\s*([A-Z][a-z]{2}) (\d{1,2}), (\d{4})"', blk)
    d = None
    if m:
        try: d = datetime.datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%b %d %Y").date()
        except ValueError: d = None
    dressed = blk.split("\n  S:")[0]
    return d, {_nrm(f + " " + l) for f, l in re.findall(r'\[\d+,"([^"]*)","([^"]*)"', dressed)}

DISC = {"whl": (WHL_DISC_URL, parse_whl_discipline), "qmjhl": (QMJHL_DISC_URL, parse_qmjhl_discipline),
        "ushl": (USHL_DISC_URL, parse_ushl_discipline)}

def league_discipline(lg, src, state, now, games):
    """Active suspensions for the WHL / QMJHL, by team. A player listed on the league's discipline page counts as
    suspended until he has dressed for one game after it (seen in his team's posted lineup), or his team has played
    clearly more games than the suspension length since then, or 45 days have passed."""
    url, parse = DISC[lg]
    if now.timestamp() - state.get("disc:" + lg, 0) >= DISC_EVERY_H * 3600:
        try:
            rows = parse(get(url))
            if rows: state[f"disc:{lg}:rows"] = rows; state["disc:" + lg] = now.timestamp()
            else: print(lg, "discipline: nothing parsed")
        except Exception as e:
            print(lg, "discipline fetch failed:", e)
    rows = state.get(f"disc:{lg}:rows") or []
    done = set(state.get(f"disc:{lg}:done") or [])
    out = {}
    for r in rows:
        rid = r["date"] + "|" + r["name"]
        if rid in done: continue
        after = r.get("after", r["date"])                      # first date a game can count as "back in the lineup"
        sd = datetime.date.fromisoformat(after)
        if (now.date() - sd).days > 45: continue
        if games is None and (now.date() - sd).days > 7 * r["games"] + 14: continue   # no schedule feed (USHL): time limit instead
        gd, dressed = lineup_info(src, r["key"])
        if gd and gd >= sd and _nrm(r["name"]) in dressed:          # back in the lineup -> suspension served
            done.add(rid); print(lg, "suspension served:", r["name"]); continue
        if games is not None:
            played = sum(1 for g in games if g.get("date_played", "") >= after and g["date_played"] <= str(now.date())
                         and (g.get("final") == "1" or g["date_played"] < str(now.date()))
                         and r["key"] in (team_key(g["home_team_name"], lg), team_key(g["visiting_team_name"], lg)))
            if played > r["games"] + 2: continue
        first, _, last = r["name"].partition(" ")
        if any(_nrm(e[0] + " " + e[1]) == _nrm(r["name"]) for e in out.get(r["key"], [])): continue
        out.setdefault(r["key"], []).append([first, last, "", r["desc"], "", None])
    state[f"disc:{lg}:done"] = sorted(done)
    return out

# ------------------------------------------------------------------- the run
def game_start(g):
    try:
        return datetime.datetime.fromisoformat(g["GameDateISO8601"])
    except Exception:
        return datetime.datetime.combine(datetime.date.fromisoformat(g["date_played"]),
                                         datetime.time.fromisoformat(g["schedule_time"]), ET)

def local_stamp(g):
    """The arena's own wall-clock puck drop (what the league shows locally), but only when it agrees with the feed's own
    ISO time. Used so X posts can say "7:00 PM MT" for a game in Alberta instead of converting everything to Eastern."""
    try:
        loc = datetime.datetime.combine(datetime.date.fromisoformat(g["date_played"]), datetime.time.fromisoformat(g["schedule_time"]))
        iso = datetime.datetime.fromisoformat(g["GameDateISO8601"]).replace(tzinfo=None)
        return loc.isoformat() if loc == iso else ""
    except Exception:
        return ""

def fmt_date(d): return d.strftime("%b ") + str(d.day) + d.strftime(", %Y")

def day_label(g, start):
    """"Today" for a game that starts at 4:30 PM or earlier (arena local time), "Tonight" for 5:00 PM or later."""
    try: t = datetime.time.fromisoformat(g["schedule_time"])
    except Exception: t = start.astimezone(ET).time()
    return "Today" if t <= datetime.time(16, 30) else "Tonight"

def pdf_text(url):
    try:
        b = get(url, binary=True)
    except Exception:
        return None
    if not b.startswith(b"%PDF"): return None
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(b); f.flush()
        return subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, text=True).stdout

def main():
    now = datetime.datetime.now(ET)
    if len(sys.argv) > 1: now = datetime.datetime.fromisoformat(sys.argv[1]).replace(tzinfo=ET)
    today, tomorrow = now.date(), now.date() + datetime.timedelta(days=1)
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    src = open(INDEX, encoding="utf-8").read()
    sched_out, changed, cache = {}, False, {}
    new_posts = []
    lg_games = {}
    src, ch0 = refresh_injuries(src, state, now)
    changed = changed or ch0
    for lg, cfg in LEAGUES.items():
        try:
            games = feed(cfg["client"], "schedule", season_id=cfg["season"], team_id=0, league_id=cfg["league_id"])["Schedule"]
        except Exception as e:
            print(lg, "schedule fetch failed:", e); continue
        lg_games[lg] = games
        # tomorrow's times (anticipation)
        sched_out[lg] = [{"id": g["game_id"], "time": g["schedule_time"][:5], "et": game_start(g).astimezone(ET).strftime("%H:%M"),
                          "home": g["home_team_name"], "away": g["visiting_team_name"]}
                         for g in games if g["date_played"] == str(tomorrow)]
        sched_out[lg].sort(key=lambda x: x["time"])
        for g in games:
            if g["date_played"] not in (str(today), str(today - datetime.timedelta(days=1))): continue
            start = game_start(g)
            gid = g["game_id"]; final = g.get("final") == "1"
            sides = [("home", g["home_team_name"], g["home_team_code"], g["visiting_team_name"], "vs"),
                     ("away", g["visiting_team_name"], g["visiting_team_code"], g["home_team_name"], "at")]
            for side, tname, code, opp, vsat in sides:
                key = team_key(tname, lg)
                if not key: continue
                sk = f"{lg}:{gid}:{side}"
                st = state.get(sk, {})
                if st.get("done"):
                    if final and not st.get("flipped"):
                        src = set_game_text(src, key, prefix="Last game"); st["flipped"] = True; changed = True
                    elif not final:      # keep the Today / Tonight word in step with the puck-drop time
                        s2 = set_game_text(src, key, prefix=day_label(g, start))
                        if s2 != src: src = s2; changed = True
                    state[sk] = st; continue
                due = start - datetime.timedelta(minutes=LEAD_MIN) <= now <= start + datetime.timedelta(hours=GIVE_UP_H)
                if not due: continue
                if cfg.get("combined"):
                    if (lg, gid) not in cache:
                        t = pdf_text(cfg["pdf"].format(gid=gid, vis=g["visiting_team_code"].upper(), loc=g["home_team_code"].upper(), date=g["date_played"]))
                        cache[(lg, gid)] = parse_qmjhl(t) if t else None
                    card = (cache[(lg, gid)] or {}).get("loc" if side == "home" else "vis")
                    if not card: print("not posted yet:", tname, gid); continue
                else:
                    text = pdf_text(cfg["pdf"].format(gid=gid, code=code, date=g["date_played"]))
                    card = parse_card(text) if text else None
                    if (not card or len(card["players"]) < 12 or len(card["F"]) < 2 or len(card["D"]) < 2) and cfg.get("alt_pdf"):
                        if (lg, gid) not in cache:
                            t2 = pdf_text(cfg["alt_pdf"].format(gid=gid, vis=g["visiting_team_code"].upper(), loc=g["home_team_code"].upper(), date=g["date_played"]))
                            try: cache[(lg, gid)] = parse_ohl_sheet(t2) if t2 else None
                            except Exception as e: print("combined sheet parse failed", gid, e); cache[(lg, gid)] = None
                        alt = (cache[(lg, gid)] or {}).get("loc" if side == "home" else "vis")
                        if alt and len(alt["players"]) >= 12 and len(alt["F"]) >= 2 and len(alt["D"]) >= 2:
                            card = alt; print("using the combined game sheet for", tname, gid)
                    if not card: print("not posted yet:", tname, gid); continue
                if len(card["players"]) < 12 or len(card["F"]) < 2 or len(card["D"]) < 2:
                    print("could not parse card:", tname, gid); continue      # never post a lineup with no defence pairs
                ent, caps, nums = build_entry(card)
                nf = sum(1 for r in ent["F"] for p in r if p and p != "h"); nd = sum(len(r) for r in ent["D"])
                if nf < 11 or nd < 5:
                    # a sheet read while the team is still filling it in (Niagara, Dec 31: 9 forwards, the card and the league's
                    # sheet were both completed a minute later). 11 forwards or 5 defencemen is normal; fewer means wait, but a
                    # short lineup that stays the same for SHORT_WAIT_MIN is the team's real one (Kelowna, Jan 1: 10 F and 7 D)
                    sig = json.dumps([ent["F"], ent["D"]], sort_keys=True)
                    inc = state.get("short:" + sk)
                    if not inc or inc[0] != sig:
                        state["short:" + sk] = [sig, now.timestamp()]
                        print("lineup incomplete (%d F, %d D), waiting:" % (nf, nd), tname, gid); continue
                    if now.timestamp() - inc[1] < SHORT_WAIT_MIN * 60:
                        print("lineup incomplete (%d F, %d D), unchanged for %d min, waiting:" % (nf, nd, (now.timestamp() - inc[1]) // 60), tname, gid); continue
                    print("short lineup (%d F, %d D) unchanged for %d min: taking it as the real lineup:" % (nf, nd, SHORT_WAIT_MIN), tname, gid)
                    state.pop("short:" + sk, None)
                scr = []
                rnums = None                      # jersey numbers still on the roster (None = unknown)
                gset = set()                      # roster goalies who are not on the card
                try:
                    if cfg.get("combined"): raise StopIteration
                    tid = g["home_team"] if side == "home" else g["visiting_team"]
                    ros = []
                    flatten_roster(feed(cfg["client"], "roster", season_id=cfg["season"], team_id=tid)["Roster"], ros)
                    if not ros: raise ValueError("empty roster")
                    scr = sorted([[int(r["tp_jersey_number"]), r["first_name"], r["last_name"]] for r in ros
                                  if r.get("active") == "1" and r.get("tp_jersey_number", "").isdigit()
                                  and int(r["tp_jersey_number"]) not in nums])
                    rnums = set(nums) | {r[0] for r in scr}
                    gset = {int(r["tp_jersey_number"]) for r in ros if r.get("position") == "G" and r.get("active") == "1"
                            and r.get("tp_jersey_number", "").isdigit() and int(r["tp_jersey_number"]) not in nums}
                except StopIteration:
                    scr = card["scratch"]
                    pl = pl_numbers(src, key)      # the QMJHL card only lists that night's scratches, so use the full roster too
                    rnums = None if pl is None else set(nums) | {r[0] for r in scr} | pl
                except Exception as e:
                    print("roster fetch failed", tname, e)
                # the card lists only one goalie but a second roster goalie is among the scratches -> he is the backup
                if len(ent["G"]) == 1 and gset:
                    cand = [r for r in scr if r[0] in gset]
                    if cand:
                        bk = max(cand, key=lambda r: goalie_gp(src, key, r[0]))
                        ent["G"].append(bk[:3])
                        scr = [r for r in scr if r[0] != bk[0]]
                        print("backup goalie from scratches:", key, bk[0])
                d = datetime.date.fromisoformat(g["date_played"])
                label = "Last game" if final else day_label(g, start)
                opp = opp.replace(", ", " ")
                game = f"{label}: <b>{vsat} {opp}</b> · {fmt_date(d)}"
                w = cfg["what"]
                if lg == "qmjhl":
                    note = "Lines are from the QMJHL’s official lineup card for the game. Scratches are the players the card lists as out of the lineup (healthy scratches, injured or ill)."
                else: note = (f"Lines are from the {cfg['label']}’s official lineup {w} for the " +
                        (f"{d.strftime('%b')} {d.day} game. " if lg == "ohl" else "game. ") +
                        f"The {w} doesn’t list scratches, so the scratch list is the players on the team’s roster "
                        f"who weren’t on the {w} (some may be injured or away).")
                b = find_block(src, key)
                if not b: print("no block for", key); continue
                src = src[:b[0]] + emit(game, fmt_date(d), note, ent, scr) + src[b[1]:]
                src = update_cap(src, key, caps, nums, rnums)
                state[sk] = {"done": True, "flipped": final}; changed = True
                print("updated", key, gid)
                if not final:    # a lineup for a game still to be played -> queue it for the X account
                    new_posts.append({"id": sk, "lg": lg, "key": key, "team": tname.replace(", ", " "), "opp": opp,
                                      "vsat": vsat, "start": start.astimezone(ET).isoformat(),
                                      "local": local_stamp(g), "zone": g.get("timezone") or "",
                                      "entry": ent, "queued": now.isoformat()})
    for lg in DISC:
        try:
            src, ch = update_susp(src, lg, "", league_discipline(lg, src, state, now, lg_games.get(lg)), DISC[lg][0])
            if ch: print(lg, "suspensions updated"); changed = True
        except Exception as e:
            print(lg, "suspensions failed:", e)
    if new_posts:
        try:
            q = json.load(open(XQUEUE)) if os.path.exists(XQUEUE) else []
        except Exception:
            q = []
        have = {x.get("id") for x in q}
        q += [x for x in new_posts if x["id"] not in have]
        json.dump(q, open(XQUEUE, "w"), ensure_ascii=False, indent=1)
    json.dump(sched_out, open(SCHED, "w"), indent=1, sort_keys=True)
    json.dump(state, open(STATE, "w"), indent=1, sort_keys=True)
    if changed: open(INDEX, "w", encoding="utf-8", newline="\r\n" if b"\r\n" in open(INDEX, "rb").read(4096) else "\n").write(src)   # keep the page's own line endings

if __name__ == "__main__":
    main()
