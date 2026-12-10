#!/usr/bin/env python3
"""NCAA extras for the team cards on the lineup pages.

1. Conference standings: rank in the conference and overall record (W-L-T), read from College Hockey News'
   public standings page (https://www.collegehockeynews.com/reports/standings.php).
2. Each team's most recent final scores (newest first, up to six): from the same NCAA.com scoreboard data ncaa_live.py reads, looking back two weeks,
   so a "Last game" from a few days ago still gets its score.

Run every few hours by .github/workflows/ncaa-extra.yml, which pushes the file to the separate "ncaa-extra" branch
(so updates never rebuild the site). The page reads it from there.
Usage: ncaa_extra.py OUT.json   (OUT.json may already hold the previous version; it is only rewritten when something changed)
Exit codes: 0 = written, 10 = nothing changed, 1 = both sources failed.
"""
import datetime, json, os, sys, urllib.request
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ncaa_live import ET, canon, fetch_day   # same scoreboard query and team-slug matching as the live scores

STANDINGS_URL = "https://www.collegehockeynews.com/reports/standings.php"
UA = {"User-Agent": "TopSixHockey-standings (topsixhockey.ca)"}
LOOKBACK_DAYS = 14


class Tables(HTMLParser):
    """Collects the standings tables: each <table class="data"> has a conference heading row, then one row per team."""

    def __init__(self):
        super().__init__()
        self.tables, self.t, self.row, self.cell, self.heading = [], None, None, None, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "table" and "data" in (a.get("class") or ""):
            self.t = {"conf": "", "rows": []}
            self.tables.append(self.t)
        elif self.t is None:
            return
        elif tag == "tr":
            self.row, self.heading = [], "stats-section" in (a.get("class") or "")
        elif tag in ("td", "th") and self.row is not None:
            self.cell = {"txt": "", "style": a.get("style") or ""}
            self.row.append(self.cell)

    def handle_endtag(self, tag):
        if self.t is None:
            return
        if tag in ("td", "th"):
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if self.heading:
                self.t["conf"] = " ".join(self.row[0]["txt"].split()) if self.row else ""
            else:
                self.t["rows"].append(self.row)
            self.row = None
        elif tag == "table":
            self.t = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell["txt"] += data


def standings():
    req = urllib.request.Request(STANDINGS_URL, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        page = r.read().decode("utf-8", "replace")
    p = Tables()
    p.feed(page)
    out = []
    for t in p.tables:
        rank = None
        for row in t["rows"]:
            cells = [" ".join(c["txt"].split()) for c in row]
            # the thick divider cell separates the conference columns from the overall ones: overall GP, W, L, T follow it
            sep = next((i for i, c in enumerate(row) if "3px" in c["style"]), -1)
            if sep < 2 or len(cells) < sep + 5:
                continue
            name, (w, l, ti) = cells[1], cells[sep + 2:sep + 5]
            if not name or not (w.isdigit() and l.isdigit() and ti.isdigit()):
                continue
            if cells[0].isdigit():
                rank = int(cells[0])   # a blank rank means tied with the team above
            out.append({"conf": t["conf"], "name": name, "rank": rank, "w": int(w), "l": int(l), "t": int(ti)})
    return out


def last_games(now):
    season = now.year if now.month >= 8 else now.year - 1
    last, ok = {}, 0
    for off in range(LOOKBACK_DAYS + 1):
        day = (now - datetime.timedelta(days=off)).date()
        try:
            contests = fetch_day(day, season)
            ok += 1
        except Exception as e:
            print("scoreboard error for", day, "-", e)
            continue
        for c in contests:
            teams = c.get("teams") or []
            if c.get("gameState") != "F" or len(teams) != 2:
                continue
            sd = (c.get("startDate") or "").split("/")
            date = "%s-%s-%s" % (sd[2], sd[0], sd[1]) if len(sd) == 3 else day.isoformat()
            for i, t in enumerate(teams):
                o, key = teams[1 - i], canon(t)
                if not key or t.get("score") in (None, "") or o.get("score") in (None, ""):
                    continue
                g = {"date": date, "start": c.get("startTimeEpoch") or 0, "name": t.get("nameShort"), "home": bool(t.get("isHome")),
                     "opp": o.get("nameShort"), "us": int(t["score"]), "them": int(o["score"]), "period": c.get("currentPeriod") or ""}
                last.setdefault(key, []).append(g)
    if not ok:
        return None
    # newest first, a few per team: the page matches the game by date, and the saved lineup can be a game or two behind
    return {k: sorted(v, key=lambda g: (g["date"], g["start"]), reverse=True)[:6] for k, v in last.items()}


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "ncaa_extra.json"
    now = datetime.datetime.now(ET)
    try:
        old = json.load(open(out_path, encoding="utf-8"))
    except Exception:
        old = {}
    try:
        st = standings()
        print("standings:", len(st), "teams")
    except Exception as e:
        print("standings error -", e)
        st = None
    lg = last_games(now)
    if lg is not None:
        print("recent finals:", len(lg), "teams")
    if st is None and lg is None:
        return 1
    new = {"standings": st if st else old.get("standings"), "last": lg if lg is not None else old.get("last")}
    if {k: old.get(k) for k in new} == new:
        print("no change")
        return 10
    new["updated"] = now.isoformat(timespec="seconds")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, indent=1)
    print("saved", out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
