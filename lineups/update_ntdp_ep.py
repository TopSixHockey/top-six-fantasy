#!/usr/bin/env python3
"""NTDP stat lines from Elite Prospects -> var NTDP_EP in index.html.

The HockeyTech feed only has the USA Hockey NTDP's USHL games. Elite Prospects lists each player's full NTDP season
(every game the U.S. National U17 / U18 Team played: USHL, college exhibitions, international events), so the site
shows that line instead, in past-seasons pop-ups (all leagues) and in the NTDP players' current stat line.

Reads https://www.eliteprospects.com/league/ntdp/stats/<season> (skaters) and ...?tab=goalies for every season from
FIRST_SEASON to the current one. Players are keyed by season and normalized name (same normalization as the page).

  NTDP_EP = {"2025-26": {"carter meyer": [["U17","S",41,18,27,45,null,89], ["U18","S",29,11,14,25,10,41]], ...}}
  skater row: [team, "S", GP, G, A, PTS, +/-, PIM]     goalie row: [team, "G", GP, GAA, SV%, W, L, T, SO]

  python lineups/update_ntdp_ep.py [--dry]
"""
import datetime, json, os, re, sys, time, unicodedata, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.html")
FIRST_SEASON = 2016   # 2016-17: old enough for every NCAA senior on the site
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9"}


def nrm(s):   # = injNrm() on the page
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", s)).strip()


def page(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                h = r.read().decode("utf-8", "replace")
            m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S)
            return json.loads(m.group(1))["props"]["pageProps"]
        except Exception:
            if i == 2: raise
            time.sleep(5 + 10 * i)


def team_tag(name):
    m = re.search(r"U(1[78])", name or "")
    return "U" + m.group(1) if m else None


def season_rows(slug, goalies):
    out, pg = [], 1
    while True:
        url = "https://www.eliteprospects.com/league/ntdp/stats/%s?%spage=%d" % (slug, "tab=goalies&" if goalies else "", pg)
        pp = page(url)
        st = (pp.get("goalieStats") if goalies else pp.get("skaterStats")) or {}
        st = st.get("stats") or {}
        for e in st.get("edges") or []:
            r, tag = e.get("regularStats"), team_tag(e.get("teamName"))
            if not (r and tag and e.get("player", {}).get("name")): continue
            out.append((e["player"]["name"], tag, r))
        if not (st.get("pageInfo") or {}).get("hasNextPage") or pg >= 5: break
        pg += 1; time.sleep(1.5)
    return out


def num(v):
    if v in (None, "", "-"): return None
    try: return float(v) if isinstance(v, str) and "." in v else int(v)
    except ValueError: return None


def build():
    today = datetime.date.today()
    last = today.year if today.month >= 8 else today.year - 1
    data = {}
    for y in range(FIRST_SEASON, last + 1):
        slug, key = "%d-%d" % (y, y + 1), "%d-%02d" % (y, (y + 1) % 100)
        season = {}
        for name, tag, r in season_rows(slug, False):
            season.setdefault(nrm(name), []).append([tag, "S", num(r.get("GP")), num(r.get("G")), num(r.get("A")), num(r.get("PTS")), num(r.get("PM")), num(r.get("PIM"))])
        time.sleep(1.5)
        for name, tag, r in season_rows(slug, True):
            gaa, sv = r.get("GAA"), r.get("SVP")
            season.setdefault(nrm(name), []).append([tag, "G", num(r.get("GP")), gaa if gaa not in (None, "-") else None, sv if sv not in (None, "-") else None,
                                                     num(r.get("W")), num(r.get("L")), num(r.get("T")), num(r.get("SO"))])
        time.sleep(1.5)
        if season: data[key] = season
        print("%s: %d players" % (key, len(season)))
    return data


def main(dry=False):
    data = build()
    if len(data) < 3:
        print("Too few NTDP seasons read from Elite Prospects; leaving the site as it is"); return
    if dry: return
    raw = open(INDEX, "rb").read().decode("utf-8")
    i = raw.find("var NTDP_EP = ")
    if i < 0: print("index.html has no var NTDP_EP"); return
    j = i + len("var NTDP_EP = ")
    old, end = json.JSONDecoder().raw_decode(raw[j:])
    for k, v in old.items():   # keep seasons that could not be read this time
        data.setdefault(k, v)
    new = raw[:j] + json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + raw[j + end:]
    if new != raw:
        open(INDEX, "wb").write(new.encode("utf-8")); print("index.html updated")
    else:
        print("No change")


if __name__ == "__main__":
    main("--dry" in sys.argv)
