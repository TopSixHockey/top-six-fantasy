#!/usr/bin/env python3
"""Alumni in the NCAA: which OHL / WHL / QMJHL / USHL teams each NCAA player on the site has played for.

1. Opens index.html in headless Chrome (like shots.py) and lists every player on every NCAA team's lineup page
   (forwards, defence, goalies and scratches) with his birth date, plus the site's team names.
2. For each player not already in lineups/ncaa_alumni_cache.json, looks him up in the OHL, WHL, QMJHL and USHL
   HockeyTech feeds (same feeds the site's past-seasons pop-up uses): exact name AND birth date must match.
   Regular-season rows with at least one game played are kept. A player's junior history does not change once he
   is in college, so each player is looked up once; failed look-ups are retried on the next run.
3. Writes var NCAA_ALUM = {"<ncaa team key>|<normalized name>": {"<team key>": "<seasons>"}} into index.html.
   The page builds each OHL/WHL/QMJHL/USHL team's "Alumni in the NCAA" list from it and the current NCAA lineups.

Usage: python lineups/ncaa_alumni.py [--dry]
"""
import concurrent.futures, contextlib, functools, http.server, json, os, re, sys, threading, time, unicodedata, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.html")
CACHE = os.path.join(ROOT, "lineups", "ncaa_alumni_cache.json")
FEEDS = {  # site league -> (HockeyTech client code, key)
    "OHL": ("ohl", "f1aa699db3d81487"), "WHL": ("whl", "f1aa699db3d81487"),
    "QMJHL": ("lhjmq", "f1aa699db3d81487"), "USHL": ("ushl", "e828f89b243dc43f"),
}
NTDP = ["ushl_usntdp17", "ushl_usntdp18"]
# former names of teams that are on the site (normalized name -> site key); unmatched names are printed by each run
EXTRA = {"OHL": {"mississauga steelheads": "brampton", "hamilton bulldogs": "hamilton"}, "QMJHL": {}, "WHL": {}, "USHL": {}}
JS_DUMP = """
() => {
  const out = [], names = {};
  for (const k of Object.keys(L)) {
    if (!/^ncaa_/.test(k) || !L[k]) continue;
    const seen = {};
    const walk = x => { if (!Array.isArray(x)) return;
      if (x.length >= 3 && typeof x[0] === 'number' && typeof x[1] === 'string') {
        if (seen[x[0]]) return; seen[x[0]] = 1;
        const p = (PL[k] || {})[x[0]] || {};
        out.push({k, n: x[0], first: x[1], last: x[2], dob: p.dob || ''});
      } else x.forEach(walk); };
    ['F', 'D', 'G', 'S'].forEach(s => walk(L[k][s]));
  }
  for (const k of Object.keys(C)) if (!/^(ncaa_|wjc_)/.test(k)) names[k] = C[k][0];
  return {players: out, names, alias: (typeof TLA !== 'undefined') ? TLA : {}};
}
"""


def nrm(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", s)).strip()


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def dump_page():
    from playwright.sync_api import sync_playwright
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=ROOT))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    pw = sync_playwright().start()
    try:
        try: br = pw.chromium.launch(channel="chrome", args=["--no-sandbox"])
        except Exception: br = pw.chromium.launch(args=["--no-sandbox"])
        pg = br.new_page()
        pg.add_init_script("try{localStorage.setItem('tsh_analytics_consent','denied')}catch(e){}")
        # the Atlantic Hockey preview code loads those teams too (the page only lists teams that are public)
        pg.goto("http://127.0.0.1:%d/index.html?aha=top6-aha-5d2e" % httpd.server_address[1], wait_until="load")
        pg.wait_for_timeout(1500)
        return pg.evaluate(JS_DUMP)
    finally:
        with contextlib.suppress(Exception): br.close()
        with contextlib.suppress(Exception): pw.stop()
        with contextlib.suppress(Exception): httpd.shutdown()


def get_json(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "TopSixHockey-alumni-bot"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except Exception:
            if i == tries - 1: raise
            time.sleep(2 + 3 * i)


def lookup(first, last, dob):
    """-> list of [league, team name, season, games] for every league where name + birth date match."""
    full, rows = "%s %s" % (first, last), []
    want = nrm(full)
    for lg, (code, key) in FEEDS.items():
        base = "https://lscluster.hockeytech.com/feed/index.php?feed=modulekit&key=%s&lang=en&fmt=json&client_code=%s" % (key, code)
        pid = None
        for term in (full, last):
            term = re.sub(r"\s+", " ", re.sub(r"['’`.]", " ", term)).strip()
            s = get_json(base + "&view=searchplayers&search_term=" + urllib.parse.quote(term))
            hits = [h for h in ((s.get("SiteKit") or {}).get("Searchplayers") or [])
                    if (h.get("birthdate") or "")[:10] == dob and (nrm(h.get("first_name", "") + " " + h.get("last_name", "")) == want
                                                                  or nrm(h.get("last_name", "")) == nrm(last))]
            if len({h.get("player_id") for h in hits}) == 1:
                pid = hits[0]["player_id"]; break
        if not pid: continue
        p = get_json(base + "&view=player&category=seasonstats&player_id=%s" % pid)
        for r in ((p.get("SiteKit") or {}).get("Player") or {}).get("regular") or []:
            team, sn = r.get("team_name") or "", str(r.get("season_name") or "")
            if not team or re.search(r"\((OHL|WHL|QMJHL)\)", team, re.I) or team.strip().startswith("-") or re.match(r"(?i)total", sn):
                continue
            try: gp = int(float(r.get("games_played") or 0))
            except ValueError: gp = 0
            m = re.search(r"(\d{4})-(\d{2,4})", sn)
            if gp > 0 and m:
                rows.append([lg, team, "%s-%s" % (m.group(1), m.group(2)[-2:]), gp])
    return rows


def team_keys(lg, team, names, alias):
    """HockeyTech team name -> site team keys (a list; the NTDP counts for both NTDP teams). Unknown names -> []."""
    t = nrm(team)
    if lg == "USHL" and re.search(r"ntdp|team usa|usa hockey|national", t):
        return NTDP
    pre = {"WHL": "whl_", "QMJHL": "qmjhl_", "USHL": "ushl_"}.get(lg)
    def in_lg(k): return k.startswith(pre) if pre else not k.startswith(("whl_", "qmjhl_", "ushl_", "ncaa_", "wjc_"))
    ks = [k for k, v in names.items() if in_lg(k) and nrm(v) == t]
    if not ks and t in alias and in_lg(alias[t]): ks = [alias[t]]
    if not ks and t in EXTRA.get(lg, {}): ks = [EXTRA[lg][t]]
    return ks[:1]


def seasons_txt(ss):
    ss = sorted(set(ss))
    return ss[0] if len(ss) == 1 else "%s to %s" % (ss[0], ss[-1])


def main(dry=False):
    d = dump_page()
    players, names, alias = d["players"], d["names"], {nrm(a): k for a, k in (d.get("alias") or {}).items()}
    print("NCAA players on lineup pages: %d (%d without a birth date)" % (len(players), sum(1 for p in players if not p["dob"])))
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    todo = {}
    for p in players:
        if not p["dob"]: continue
        ck = "%s %s|%s" % (p["first"], p["last"], p["dob"])
        if ck not in cache or not cache[ck].get("ok"):
            todo[ck] = p
    print("To look up: %d" % len(todo))

    def work(item):
        ck, p = item
        try: return ck, {"ok": True, "t": lookup(p["first"], p["last"], p["dob"]), "at": int(time.time())}
        except Exception as e: return ck, {"ok": False, "err": str(e)[:200], "at": int(time.time())}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for i, (ck, res) in enumerate(ex.map(work, list(todo.items())), 1):
            cache[ck] = res
            if i % 100 == 0: print("  looked up %d / %d" % (i, len(todo)))
    bad = sum(1 for v in cache.values() if not v.get("ok"))
    if bad: print("Look-ups that failed (retried next run): %d" % bad)

    alum, unknown = {}, set()
    for p in players:
        if not p["dob"]: continue
        rec = cache.get("%s %s|%s" % (p["first"], p["last"], p["dob"])) or {}
        teams = {}
        for lg, team, season, gp in rec.get("t", []):
            ks = team_keys(lg, team, names, alias)
            if not ks: unknown.add("%s|%s" % (lg, team)); continue
            for k in ks: teams.setdefault(k, []).append(season)
        if teams:
            alum["%s|%s" % (p["k"], nrm(p["first"] + " " + p["last"]))] = {k: seasons_txt(v) for k, v in sorted(teams.items())}
    if unknown: print("Team names not matched to a site team (ignored): %s" % ", ".join(sorted(unknown)[:60]))
    per = {}
    for v in alum.values():
        for k in v: per[k] = per.get(k, 0) + 1
    print("NCAA players with OHL/WHL/QMJHL/USHL teams on the site: %d; teams with alumni: %d" % (len(alum), len(per)))
    print("Most alumni: " + ", ".join("%s %d" % (k, n) for k, n in sorted(per.items(), key=lambda x: -x[1])[:10]))
    if dry: return
    json.dump(cache, open(CACHE, "w"), indent=0, ensure_ascii=False, sort_keys=True)
    raw = open(INDEX, "rb").read().decode("utf-8")
    i = raw.find("var NCAA_ALUM = ")
    if i < 0: print("index.html has no var NCAA_ALUM placeholder"); return
    j = i + len("var NCAA_ALUM = ")
    _, end = json.JSONDecoder().raw_decode(raw[j:])
    new = raw[:j] + json.dumps(alum, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + raw[j + end:]
    if new != raw:
        open(INDEX, "wb").write(new.encode("utf-8"))
        print("index.html updated")
    else:
        print("No change")


if __name__ == "__main__":
    main("--dry" in sys.argv)
