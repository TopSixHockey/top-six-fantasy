#!/usr/bin/env python3
"""Weekly ranking updater for the lineup pages.

Writes two small files that the site reads for the ranking badge next to each team logo:
  lineups/chl_top10.json   CHL Top 10 (chl.ca), team key -> rank 1..10
  lineups/ncaa_top20.json  USCHO.com Division I Men's Poll, team key -> rank 1..20

Safe by design: a file is only rewritten after a complete, fully matched list was read.
If a page cannot be read or a team name is unknown, the old file is left alone and the
script exits with an error so the GitHub Actions run shows as failed (you get an email).
"""
import datetime
import html
import json
import pathlib
import re
import sys
import unicodedata
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHL_FILE = ROOT / "lineups" / "chl_top10.json"
NCAA_FILE = ROOT / "lineups" / "ncaa_top20.json"
USCHO_URL = "https://www.collegehockeyinc.com/mens-national-polls/"

# USCHO short names that do not become the site key by simple lowercasing.
NCAA_OVERRIDES = {
    "miami": "ncaa_miamioh",
    "massachusetts": "ncaa_umass",
    "umass": "ncaa_umass",
    "newhampshire": "ncaa_unh",
    "minnesotaduluth": "ncaa_minnesotaduluth",
    "umd": "ncaa_minnesotaduluth",
    "omaha": "ncaa_omaha",
    "nebraskaomaha": "ncaa_omaha",
    "stthomas": "ncaa_stthomas",
    "stcloudstate": "ncaa_stcloudstate",
}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (TopSixHockey rankings bot)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def plain(h):
    h = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(h))


def norm(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s.lower())


def site_names():
    """team key -> team name, read from the colour table in index.html."""
    src = (ROOT / "index.html").read_text("utf-8", "replace")
    out = {}
    for key, name in re.findall(r'\b([a-z][a-z_0-9]*):\["([^"]+)","#', src):
        out.setdefault(key, name)
    return out


def load(path):
    try:
        return json.loads(path.read_text("utf-8"))
    except Exception:
        return {}


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", "utf-8")


def season_label(today):
    y = today.year if today.month >= 8 else today.year - 1
    return "%d-%02d" % (y, (y + 1) % 100)


def chl_update(today):
    prev = load(CHL_FILE)
    m = re.search(r"Week (\d+)", prev.get("source", ""))
    last = int(m.group(1)) if m else 0
    season = season_label(today)
    names = {norm(n): k for k, n in site_names().items() if not k.startswith("ncaa_")}
    for week in range(last + 1, last + 4):
        found = None
        for slug in ("week-%d" % week, "week-%d-%d" % (week, week + 1)):
            url = "https://chl.ca/article/%s-chl-top-10-rankings-%s" % (season, slug)
            try:
                found = (url, get(url))
                break
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
        if not found:
            continue
        url, page = found
        text = plain(page)
        rows = re.findall(r"(?<![\d.])(\d{1,2})\.\s+([^():]{3,40}?)\s+\((OHL|WHL|QMJHL)\)", text)
        ranks, want = {}, 1
        for n, team, _lg in rows:
            if int(n) == want:
                key = names.get(norm(team))
                if not key:
                    raise RuntimeError("CHL: unknown team name %r" % team)
                ranks[key] = want
                want += 1
                if want > 10:
                    break
        if want != 11:
            raise RuntimeError("CHL: could not read a full Top 10 from %s" % url)
        label = "Week %d" % week if "week-%d-%d" % (week, week + 1) not in url else "Week %d & %d" % (week, week + 1)
        data = {"asof": today.isoformat(), "source": "CHL Top 10 weekly ranking (chl.ca), " + label, "ranks": ranks}
        save(CHL_FILE, data)
        print("CHL updated:", label, ranks)
        return True
    print("CHL: no newer ranking published yet (last was week %d)" % last)
    return False


def ncaa_key(name):
    n = norm(name)
    return NCAA_OVERRIDES.get(n) or "ncaa_" + n


def ncaa_update():
    text = plain(get(USCHO_URL))
    m = re.search(r"USCHO\.com Division I Men.{0,3}s Poll\s*[:\-–—]?\s*([A-Z][a-z]+ \d{1,2}, \d{4})", text)
    if not m:
        raise RuntimeError("USCHO: poll heading not found")
    when = datetime.datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
    seg = text[m.end(): m.end() + 5000]
    cut = seg.find("USA Hockey")
    if cut > 0:
        seg = seg[:cut]
    seg = re.sub(r"\(\d+\)", " ", seg)
    ranks, want = {}, 1
    for n, team in re.findall(r"(?<![\d-])(\d{1,2})\s+([A-Z][^\d]*?)\s+\d+-\d+-\d+", seg):
        if int(n) == want:
            ranks[ncaa_key(team.strip())] = want
            want += 1
            if want > 20:
                break
    if want != 21:
        raise RuntimeError("USCHO: could not read a full Top 20 (got %d)" % (want - 1))
    prev = load(NCAA_FILE)
    if prev.get("asof") == when and prev.get("ranks") == ranks:
        print("USCHO: unchanged (%s)" % when)
        return False
    data = {"asof": when, "source": "USCHO.com Division I Men’s Poll, " + m.group(1), "ranks": ranks}
    save(NCAA_FILE, data)
    print("USCHO updated:", when, ranks)
    return True


def main():
    today = datetime.date.today()
    failed = False
    for fn in (lambda: chl_update(today), ncaa_update):
        try:
            fn()
        except Exception as e:  # keep going so one broken source does not block the other
            failed = True
            print("ERROR:", e, file=sys.stderr)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
