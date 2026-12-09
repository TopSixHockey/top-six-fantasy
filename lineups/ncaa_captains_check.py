#!/usr/bin/env python3
"""Daily check: compare each team's captains on the Top Six Hockey site with EliteProspects.

Read-only. It never edits index.html. It writes lineups/_captains_report.md and, when
EliteProspects shows something new that differs from the site, the workflow opens or
updates one GitHub issue so a person can decide.

Rules (set by the site owner):
  - A captain or assistant shown on a team's own lineup graphic on X is treated as true.
    EliteProspects is only used to spot differences; nothing here overrides the site.
  - Two or more captains is fine (the site pop-up says "Co-captain").
  - A team with no letters on EliteProspects is skipped.
  - A difference already reviewed is listed in lineups/captains_reviewed.json and is not
    flagged again until EliteProspects changes.
"""
import json
import os
import re
import sys
import urllib.request
from datetime import date
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

EP = {
    "ncaa_michigan": "803/univ-of-michigan",
    "ncaa_michiganstate": "1157/michigan-state-univ",
    "ncaa_notredame": "1554/univ-of-notre-dame",
    "ncaa_ohiostate": "1549/ohio-state-univ",
    "ncaa_wisconsin": "452/univ-of-wisconsin",
    "ncaa_minnesota": "776/univ-of-minnesota",
    "ncaa_pennstate": "2118/penn-state-univ",
    "ncaa_minnesotaduluth": "1794/univ-of-minnesota-duluth",
    "ncaa_miamioh": "1248/miami-univ-ohio",
    "ncaa_denver": "2034/univ-of-denver",
    "ncaa_northdakota": "1137/univ-of-north-dakota",
    "ncaa_westernmichigan": "1250/western-michigan-univ",
    "ncaa_coloradocollege": "706/colorado-college",
    "ncaa_omaha": "708/univ-of-nebraska-omaha",
    "ncaa_arizonastate": "18066/arizona-state-univ",
    "ncaa_stthomas": "2745/univ-of-st-thomas",
    "ncaa_stcloudstate": "773/st-cloud-state-univ",
    # CCHA (hidden preview on the site)
    "ncaa_augustana": "35387/augustana-univ",
    "ncaa_bemidjistate": "790/bemidji-state-univ",
    "ncaa_bowlinggreen": "1214/bowling-green-state-univ",
    "ncaa_ferrisstate": "728/ferris-state-univ",
    "ncaa_michigantech": "548/michigan-tech",
    "ncaa_lakesuperiorstate": "1792/lake-superior-state-univ",
    "ncaa_minnesotastate": "1520/minnesota-state-univ-mankato",
    "ncaa_northernmichigan": "925/northern-michigan-univ",
    # ECAC (hidden preview on the site)
    "ncaa_quinnipiac": "2078/quinnipiac-univ",
    "ncaa_union": "1366/union-college",
    "ncaa_dartmouth": "1917/dartmouth-college",
    "ncaa_clarkson": "685/clarkson-univ",
    "ncaa_rpi": "1758/rpi-rensselaer-polytech-inst",
    "ncaa_yale": "786/yale-univ",
    "ncaa_princeton": "1551/princeton-univ",
    "ncaa_harvard": "1339/harvard-univ",
    "ncaa_cornell": "840/cornell-univ",
    "ncaa_stlawrence": "1772/st-lawrence-univ",
    "ncaa_brown": "1320/brown-univ",
    # Atlantic Hockey
    "ncaa_army": "1273/army-u-s-military-academy",
    "ncaa_bentley": "2319/bentley-univ",
    "ncaa_niagara": "2110/niagara-univ",
    "ncaa_robertmorris": "1543/robert-morris-univ",
    "ncaa_sacredheart": "2299/sacred-heart-univ",
    "ncaa_airforce": "2453/air-force-academy",
    "ncaa_holycross": "1859/college-of-the-holy-cross",
    "ncaa_canisius": "1583/canisius-univ",
    # Independent
    "ncaa_alaska": "2071/univ-of-alaska-fairbanks",
    "ncaa_liu": "30556/long-island-univ",
    "ncaa_lindenwood": "35273/lindenwood-univ",
}


def season():
    t = date.today()
    y = t.year if t.month >= 7 else t.year - 1
    return "%d-%d" % (y, y + 1)


class Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.cur = [], None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.cur = []

    def handle_endtag(self, tag):
        if tag == "tr" and self.cur is not None:
            self.rows.append(re.sub(r"\s+", " ", "".join(self.cur)).strip())
            self.cur = None

    def handle_data(self, data):
        if self.cur is not None:
            self.cur.append(data)


def ep_letters(html):
    """Return {"C": [numbers], "A": [numbers]} from an EliteProspects roster page."""
    p = Rows()
    p.feed(html)
    out = {"C": set(), "A": set()}
    for r in p.rows:
        m = re.match(r'^#\s*(\d+)\s*[^"]*?\([A-Z/]+\)\s*"([CA])"', r)
        if m:
            out[m.group(2)].add(int(m.group(1)))
    return {k: sorted(v) for k, v in out.items()}


def site_caps(html):
    caps = {}
    cur = None
    pat = re.compile(r'\bK = "(ncaa_\w+)"|CAP\.(ncaa_\w+)\s*=\s*(\{[^}]*\})|CAP\[K\]\s*=\s*(\{[^}]*\})')
    start = html.find("var NCHC_DATA")
    body = html[:start] if start > 0 else html
    for m in pat.finditer(body):
        if m.group(1):
            cur = m.group(1)
        elif m.group(2):
            caps[m.group(2)] = json.loads(m.group(3))
        elif m.group(4) and cur:
            caps[cur] = json.loads(m.group(4))
    m = re.search(r"var NCHC_DATA = (\{.*\});", html)
    if m:
        for v in json.loads(m.group(1)).values():
            if v.get("k") and "cap" in v:
                caps[v["k"]] = v["cap"]
    out = {}
    for k, d in caps.items():
        out[k] = {"C": sorted(int(n) for n, x in d.items() if x == "C"),
                  "A": sorted(int(n) for n, x in d.items() if x == "A")}
    return out


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def main():
    site = site_caps(open("index.html", encoding="utf-8").read())
    try:
        reviewed = json.load(open("lineups/captains_reviewed.json"))
    except Exception:
        reviewed = {}
    ssn = season()
    lines, flagged, fetched = [], [], 0
    for key, path in EP.items():
        url = "https://www.eliteprospects.com/team/%s/%s" % (path, ssn)
        try:
            ep = ep_letters(get(url))
            fetched += 1
        except Exception as e:
            lines.append("| %s | could not read EliteProspects (%s) | | |" % (key, str(e)[:60]))
            continue
        s = site.get(key, {"C": [], "A": []})
        if not ep["C"] and not ep["A"]:
            lines.append("| %s | EliteProspects lists no captains, site left as is | | %s |" % (key, url))
        elif ep == s:
            lines.append("| %s | matches the site | | %s |" % (key, url))
        elif reviewed.get(key) == ep:
            lines.append("| %s | differs, already reviewed | | %s |" % (key, url))
        else:
            flagged.append(key)
            lines.append("| %s | **differs** | site C %s A %s / EliteProspects C %s A %s | %s |" % (
                key, s["C"], s["A"], ep["C"], ep["A"], url))
    table = "| Team | Result | Detail | Page |\n|---|---|---|---|\n" + "\n".join(lines)
    note = ("EliteProspects can be wrong (for example it has marked a scratched co-captain "
            "correctly in one case and listed every alternate as a captain in another). "
            "Check the team's press release or lineup graphic before changing the site.")
    body = "Captains check, season %s.\n\n%s\n\n%s\n" % (ssn, table, note)
    open("lineups/_captains_report.md", "w").write(body)
    open("lineups/_captains_flagged.txt", "w").write("\n".join(flagged))
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        open(summ, "a").write(body)
    print(body)
    if fetched == 0:
        print("Could not read any EliteProspects page.")
        sys.exit(1)


if __name__ == "__main__":
    main()
