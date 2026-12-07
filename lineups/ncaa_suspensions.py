#!/usr/bin/env python3
"""NCAA suspensions from the conferences' own news releases -> var SUSP.NCAA in index.html.

Every DISC_EVERY_H hours it reads each conference's news feed (Big Ten, CCHA, ECAC, Hockey East, NCHC, Atlantic Hockey),
opens only releases whose headline/summary talks about discipline or a suspension, and has Claude read each new release
once to pull out the player, school, number of games and the date of the incident. Results are kept in
lineups/ncaa_susp.json so a release is never read twice.

Same rule as the WHL/QMJHL/USHL suspensions: a player counts as suspended until he has dressed for one game after the
incident (seen in his team's posted lineup). There is no NCAA schedule feed here, so a time limit (7 days per game
suspended + 14 days) stands in for the games-played limit. The site shows the suspended sign by scratched players.

Secret: ANTHROPIC_API_KEY (never printed). Prints "Claude tokens: N in / M out" for the watchdog's spending summary.
"""
import datetime, html as H, json, os, re, sys, urllib.request
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.html")
STATE = os.path.join(ROOT, "lineups", "ncaa_susp.json")
ET = ZoneInfo("America/New_York")
MODEL = os.environ.get("SUSP_MODEL", "claude-sonnet-5-5")
DISC_EVERY_H = 2
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
FEEDS = [  # (conference, url, kind)
    ("Big Ten", "https://bigten.org/rss.aspx?path=mhockey", "rss"),
    ("CCHA", "https://ccha.com/rss.aspx", "rss"),
    ("CCHA", "https://ccha.com/rss.aspx?path=general", "rss"),
    ("ECAC", "https://ecachockey.com/rss.aspx?path=mhockey", "rss"),
    ("ECAC", "https://ecachockey.com/rss.aspx?path=general", "rss"),
    ("NCHC", "https://nchchockey.com/rss.aspx", "rss"),
    ("Atlantic Hockey", "https://atlantichockeyamerica.com/rss.aspx?path=mhockey", "rss"),
    ("Atlantic Hockey", "https://atlantichockeyamerica.com/rss.aspx?path=general", "rss"),
    ("Hockey East", "https://www.hockeyeastonline.com/media/index.php", "hockeyeast"),
]
HINT = re.compile(r"disciplin|suspen|supplemental|ineligible|game disqualification|ruling", re.I)
URL_HINT = re.compile(r"disciplin|suspen|supplemental", re.I)


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def text_of(h):
    h = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</h\d>", "\n", h)
    t = H.unescape(re.sub(r"<[^>]+>", " ", h)).replace("\xa0", " ")
    return re.sub(r"[ \t]+", " ", re.sub(r"\n\s*\n+", "\n", t)).strip()


def feed_items(conf, url, kind):
    """-> [(conference, title, summary, link, published ISO date or '')] for items that look like discipline news."""
    out = []
    page = get(url)
    if kind == "rss":
        for it in re.findall(r"<item>(.*?)</item>", page, re.S):
            g = lambda tag: (re.search(r"<%s>(.*?)</%s>" % (tag, tag), it, re.S) or [None, ""])[1]
            title = text_of(re.sub(r"<!\[CDATA\[|\]\]>", "", g("title")))
            desc = text_of(re.sub(r"<!\[CDATA\[|\]\]>", "", g("description")))
            link = text_of(g("link")).replace("http://", "https://")
            pub = ""
            try: pub = datetime.datetime.strptime(g("pubDate").strip()[:25].strip(), "%a, %d %b %Y %H:%M:%S").date().isoformat()
            except ValueError: pass
            if HINT.search(title + " " + desc) or URL_HINT.search(link):
                out.append((conf, title, desc, link, pub))
    else:   # Hockey East press-release list
        for href, inner in re.findall(r'href=["\']([^"\']*articles/[^"\']+)["\'][^>]*>([\s\S]{0,300}?)</a>', page):
            title = text_of(inner)
            link = href if href.startswith("http") else "https://www.hockeyeastonline.com" + ("" if href.startswith("/") else "/") + href
            if "/women/" in link: continue
            if HINT.search(title) or URL_HINT.search(link):
                m = re.search(r"/(20\d\d)/(\d\d)/", link)
                out.append((conf, title, "", link, f"{m.group(1)}-{m.group(2)}-01" if m else ""))
    return out


def teams_from_index(src):
    """NCAA team keys and names on the site (all conferences, the hidden previews too)."""
    t = {}
    for k, nm in re.findall(r'"?(ncaa_[a-z0-9]+)"?\s*:\s*\["([^"]+)"', src):
        t.setdefault(k, nm)
    for k, nm in re.findall(r'"k":"(ncaa_[a-z0-9]+)","nm":"([^"]+)"', src):
        t.setdefault(k, nm)
    return t


TOK = [0, 0]


def ask_claude(conf, title, body, pub, teams):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key: raise RuntimeError("no ANTHROPIC_API_KEY")
    team_list = "\n".join(f"{k}: {v}" for k, v in sorted(teams.items()))
    prompt = (
        f"This is a news release from the {conf} college hockey conference (published {pub or 'date unknown'}).\n"
        "List every MEN'S ice hockey PLAYER it says has been suspended for one or more games. Leave out coaches, staff, "
        "fines, warnings, reprimands, women's hockey, and players who were NOT given a suspension.\n"
        "For each player return: name (first and last, as written), team_key (pick the matching key from the list below, "
        "or \"\" if the school is not in it), games (whole number of games suspended in total), incident_date (YYYY-MM-DD "
        "of the game where the incident happened; if not stated, the release date), reason (the infraction named in the release, 2-6 words, e.g. \"Checking to the head\"; \"\" if no infraction is named).\n"
        "Answer with ONLY a JSON array, [] if there are none.\n\nTeams on the site:\n" + team_list +
        "\n\nRelease title: " + title + "\n\nRelease text:\n" + body[:7000])
    payload = {"model": MODEL, "max_tokens": 800, "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=json.dumps(payload).encode(),
                                 headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        res = json.loads(r.read().decode())
    u = res.get("usage", {})
    TOK[0] += u.get("input_tokens", 0); TOK[1] += u.get("output_tokens", 0)
    txt = "".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
    m = re.search(r"\[.*\]", txt, re.S)
    rows = json.loads(m.group(0)) if m else []
    out = []
    for r in rows:
        try:
            g = int(r.get("games") or 0)
            d = datetime.date.fromisoformat(str(r.get("incident_date") or pub)[:10])
        except (ValueError, TypeError):
            continue
        k = r.get("team_key") or ""
        if g > 0 and r.get("name") and k in teams:
            out.append({"name": r["name"].strip(), "key": k, "games": g, "date": d.isoformat(),
                        "reason": (r.get("reason") or "").strip()})
    return out


def _nrm(x):
    import unicodedata
    return re.sub(r"[^a-z]+", " ", unicodedata.normalize("NFD", x).encode("ascii", "ignore").decode().lower()).strip()


def lineup_info(src, key):
    """-> (date of the team's posted lineup, set of normalized names who dressed)."""
    m = re.search(r'"k":"%s","nm":"[^"]*","game":"([^"]*)"' % re.escape(key), src)
    if m:
        game, start = m.group(1), m.end()
        end = src.find('"S":', start)
    else:
        m = re.search(r"L\.%s = \{\s*game: \"([^\"]*)\"" % re.escape(key), src)
        if not m: return None, set()
        game, start = m.group(1), m.end()
        end = src.find("S:", start)
    blk = src[start:end if end > start else start + 4000]
    d = None
    dm = re.search(r"·\s*([A-Z][a-z]{2}) (\d{1,2}), (\d{4})", game)
    if dm:
        try: d = datetime.datetime.strptime(" ".join(dm.groups()), "%b %d %Y").date()
        except ValueError: d = None
    return d, {_nrm(f + " " + l) for f, l in re.findall(r'\[\d+,"([^"]*)","([^"]*)"', blk)}


def update_susp(src, data, url):
    if "var SUSP = " not in src: return src, False
    i = src.index("var SUSP = ") + len("var SUSP = ")
    obj, end = json.JSONDecoder().raw_decode(src[i:])
    new = {"asof": "", "url": url, "t": data}
    if obj.get("NCAA") == new: return src, False
    obj["NCAA"] = new
    return src[:i] + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + src[i + end:], True


def main():
    now = datetime.datetime.now(ET)
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    st.setdefault("seen", {}); st.setdefault("done", [])
    raw = open(INDEX, "rb").read()
    crlf = b"\r\n" in raw[:4096]
    src = raw.decode("utf-8").replace("\r\n", "\n") if crlf else raw.decode("utf-8")
    teams = teams_from_index(src)

    if now.timestamp() - st.get("checked", 0) >= DISC_EVERY_H * 3600:
        items = []
        for conf, url, kind in FEEDS:
            try: items += feed_items(conf, url, kind)
            except Exception as e: print("feed failed:", conf, url, e)
        for conf, title, desc, link, pub in items:
            if link in st["seen"]: continue
            try:
                body = text_of(get(link))
                a = body.find("suspend")
                body = body[max(0, a - 2500):] if a > 2500 else body
                rows = ask_claude(conf, title, desc + "\n" + body, pub, teams)
            except Exception as e:
                print("could not read release:", link, e); continue
            st["seen"][link] = {"title": title, "conf": conf, "pub": pub, "rows": rows}
            print("read release:", conf, "|", title, "->", rows)
        st["checked"] = now.timestamp()
    if TOK[0] or TOK[1]:
        print("Claude tokens: %d in / %d out" % (TOK[0], TOK[1]))

    done = set(st["done"])
    out = {}
    for link, rec in st["seen"].items():
        for r in rec.get("rows", []):
            rid = r["date"] + "|" + r["name"] + "|" + r["key"]
            if rid in done: continue
            after = datetime.date.fromisoformat(r["date"]) + datetime.timedelta(days=1)
            age = (now.date() - after).days
            if age > 7 * r["games"] + 14: continue
            gd, dressed = lineup_info(src, r["key"])
            if gd and gd >= after and _nrm(r["name"]) in dressed:
                done.add(rid); print("NCAA suspension served:", r["name"]); continue
            first, _, last = r["name"].partition(" ")
            desc = ("One game" if r["games"] == 1 else f"{r['games']} games") + (f" ({r['reason']})" if r.get("reason") else "")
            if not any(_nrm(e[0] + " " + e[1]) == _nrm(r["name"]) for e in out.get(r["key"], [])):
                out.setdefault(r["key"], []).append([first, last, "", desc, "", None])
    st["done"] = sorted(done)
    src, ch = update_susp(src, out, "conference news releases")
    if ch:
        open(INDEX, "w", encoding="utf-8", newline="\r\n" if crlf else "\n").write(src)
        print("NCAA suspensions updated:", sum(len(v) for v in out.values()))
    json.dump(st, open(STATE, "w"), indent=1, ensure_ascii=False, sort_keys=True)


if __name__ == "__main__":
    main()
