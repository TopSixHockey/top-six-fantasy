#!/usr/bin/env python3
"""Nightly NCAA stats refresh (Big Ten, NCHC, Hockey East, CCHA) from Elite Prospects.

Reads each team's EliteProspects stats page, matches players by jersey number, and rewrites ONLY the current-season
numbers already on the site:
  - Big Ten:  the `var T = {...}` blocks (per-player "cur") and Michigan State's `var CUR = {...}`
  - NCHC / Hockey East / CCHA:  the last item (stats) of each player row in NCHC_DATA
Skater stats are [GP, G, A, PTS, +/-, PIM]; goalie stats are [GP, GAA, SV%, W, L, OTL, SO].
A player is left alone when EP has no stats line for the number, when the number is shared, when the position type
doesn't match, or when EP's games played is lower than what the site already shows (EP not caught up yet).

  python lineups/update_ncaa_stats.py            update index.html
  python lineups/update_ncaa_stats.py --dry      fetch and report, write nothing
  python lineups/update_ncaa_stats.py --probe    fetch only, print what EP returned for each team
Exit code 1 when too many teams could not be read (EP blocked us), so the workflow shows a red X.
"""
import json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(os.path.dirname(HERE), "index.html")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36")

# Big Ten: site team key -> EP id/slug
BIGTEN = {
    "ncaa_michigan": "803/univ-of-michigan", "ncaa_michiganstate": "1157/michigan-state-univ",
    "ncaa_notredame": "1554/univ-of-notre-dame", "ncaa_ohiostate": "1549/ohio-state-univ",
    "ncaa_wisconsin": "452/univ-of-wisconsin", "ncaa_minnesota": "776/univ-of-minnesota",
    "ncaa_pennstate": "2118/penn-state-univ",
}
# NCHC_DATA key (NCHC, Hockey East, CCHA) -> EP id/slug
NCHC = {
    "duluth": "1794/univ-of-minnesota-duluth", "miami": "1248/miami-univ-ohio", "denver": "2034/univ-of-denver",
    "northdakota": "1137/univ-of-north-dakota", "westernmichigan": "1250/western-michigan-univ",
    "coloradocollege": "706/colorado-college", "omaha": "708/univ-of-nebraska-omaha",
    "arizonastate": "18066/arizona-state-univ", "stthomas": "2745/univ-of-st-thomas", "stcloud": "773/st-cloud-state-univ",
    "bostoncollege": "911/boston-college", "bostonuniversity": "633/boston-univ", "maine": "606/univ-of-maine",
    "umass": "1074/umass", "unh": "1136/univ-of-new-hampshire", "northeastern": "1465/northeastern-univ",
    "providence": "713/providence-college", "vermont": "710/univ-of-vermont",
    "augustana": "35387/augustana-univ", "bemidji": "790/bemidji-state-univ", "bowlinggreen": "1214/bowling-green-state-univ",
    "ferris": "728/ferris-state-univ", "michtech": "548/michigan-tech", "lakestate": "1792/lake-superior-state-univ",
    "mnstate": "1520/minnesota-state-univ-mankato", "nmu": "925/northern-michigan-univ",
}

_pw = {}


def _next_data(html):
    a = html.find('id="__NEXT_DATA__"')
    if a < 0:
        return None
    s = html.find(">", a) + 1
    e = html.find("</script>", s)
    return json.loads(html[s:e])


def _http(u):
    req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def _browser(u):
    """Headless Chrome fallback for when plain requests are refused."""
    if "b" not in _pw:
        from playwright.sync_api import sync_playwright
        _pw["p"] = sync_playwright().start()
        try:
            _pw["b"] = _pw["p"].chromium.launch(channel="chrome", args=["--no-sandbox"])
        except Exception:
            _pw["b"] = _pw["p"].chromium.launch(args=["--no-sandbox"])
        _pw["c"] = _pw["b"].new_context(user_agent=UA, locale="en-US")
    pg = _pw["c"].new_page()
    try:
        pg.goto(u, wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_selector("#__NEXT_DATA__", state="attached", timeout=30000)
        return pg.content()
    finally:
        pg.close()


def ep_page(idslug):
    u = "https://www.eliteprospects.com/team/%s?tab=stats" % idslug
    how = None
    for fn in (_http, _browser):
        try:
            nd = _next_data(fn(u))
            if nd and "rosterList" in nd["props"]["pageProps"]:
                return nd["props"]["pageProps"], fn.__name__
        except Exception as ex:
            how = "%s: %s" % (fn.__name__, str(ex)[:120])
    raise RuntimeError(how or "no data")


def ep_team(idslug):
    """{jersey number: {"g": bool, "st": [...] or None}}; numbers worn by two players are dropped."""
    pp, how = ep_page(idslug)
    ids, seen, dup = {}, {}, set()
    for e in pp["rosterList"]["tableData"]["edges"]:
        n, p = e.get("jerseyNumber"), e["player"]
        if n is None:
            continue
        if n in seen:
            dup.add(n)
        seen[n] = p["id"]
        ids[p["id"]] = (n, p.get("position") == "G")
    stats = {}
    for key, goalie in (("initialSkaterStats", False), ("initialGoalieStats", True)):
        blk = pp.get(key) or {}
        for e in (blk.get("playerStats") or {}).get("edges") or []:
            r = e.get("regularStats")
            m = re.search(r"/player/(\d+)/", (e.get("player") or {}).get("eliteprospectsUrlPath") or "")
            if not r or not m or r.get("GP") is None:
                continue
            if goalie:
                st = [r["GP"], r.get("GAA") if r.get("GAA") not in (None, "") else "-",
                      r.get("SVP") if r.get("SVP") not in (None, "") else "-", r.get("W") or 0, r.get("L") or 0,
                      r.get("T") or 0, r.get("SO") or 0]
            else:
                st = [r["GP"], r.get("G") or 0, r.get("A") or 0, r.get("PTS") or 0, r.get("PM"), r.get("PIM") or 0]
            stats[m.group(1)] = (goalie, st)
    out = {}
    for pid, (n, g) in ids.items():
        if n in dup or pid not in stats:
            continue
        out[n] = {"g": stats[pid][0], "st": stats[pid][1]}
    return out, how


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
    EP, bad = {}, []
    allids = [("bt:" + k, v) for k, v in BIGTEN.items()] + [("nc:" + k, v) for k, v in NCHC.items()]
    for tag, ids in allids:
        for attempt in (1, 2):
            try:
                EP[tag], how = ep_team(ids)
                print("%-22s %2d players with stats (%s)" % (tag, len(EP[tag]), how))
                break
            except Exception as ex:
                if attempt == 2:
                    bad.append(tag)
                    print("%-22s FAILED: %s" % (tag, str(ex)[:160]))
                else:
                    time.sleep(3)
        time.sleep(1.2)
    if probe:
        sys.exit(0 if len(bad) < len(allids) else 1)
    if len(bad) > len(allids) * 0.25:
        print("Too many teams unreadable (%d of %d) - not touching index.html." % (len(bad), len(allids)))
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
