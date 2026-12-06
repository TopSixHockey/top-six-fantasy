#!/usr/bin/env python3
"""Weekly refresh of the NCAA commitment shown in every USHL player's pop-up (USHL_DATA in index.html).

Same sources and priority as the CHL job (update_ncaa.py), read for the USHL / NTDP rows:
  1. lineups/ncaa_commitments.json  - hand list; only entries with "team": "ushl_<team>" apply here, and they always win
  2. collegecommitments.com         - the public RinkNet commitments list
  3. collegehockeynews.com          - College Hockey News' per-school recruit lists

Players are matched by name and current team. Nothing is removed unless --clear is given AND both sites were readable.
The USHL_DATA line is edited as plain text (same compact JSON the lineup watcher writes), so key order never changes.

  python lineups/update_ushl_commitments.py                apply
  python lineups/update_ushl_commitments.py --dry          report only, nothing on the site changes
  python lineups/update_ushl_commitments.py --clear        also remove commitments that neither site lists
A report of every change is written to lineups/ushl_commitments_report.txt.
"""
import html as H, json, os, re, sys, time, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import update_lineups as U
import update_ncaa as N
import update_players as P

HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = os.path.join(HERE, "ushl_commitments_report.txt")
SCH_FIX = {"Alaska-Anchorage Seawolves": "Alaska Anchorage"}   # schools the shared short-name helper leaves with a nickname
LINE = re.compile(r"^([ \t]*var USHL_DATA = )(\{.*\})(;[ \t]*)$", re.M)


def players_of(t):
    """Every [number, first, last] in a team's F / D / G / S lists."""
    seen = set()

    def walk(x):
        if isinstance(x, list):
            if len(x) >= 3 and isinstance(x[0], int) and isinstance(x[1], str) and isinstance(x[2], str):
                yield x
            else:
                for y in x:
                    yield from walk(y)
    for sec in ("F", "D", "G", "S"):
        for r in walk(t.get(sec) or []):
            if r[0] not in seen:
                seen.add(r[0])
                yield r


def key_for(text, names):
    """Our team key for a site's 'Current Team' text, or None."""
    t = H.unescape(text or "")
    m = re.search(r"U-?(17|18)\b", t)
    if m and re.search(r"NTDP|USA|U\.S\.", t):
        return "ushl_usntdp" + m.group(1)
    b = N.tn(re.sub(r"\((USHL|NTDP)\)", "", t))
    if not b:
        return None
    for k, nm in names.items():
        if "ntdp" in k:
            continue
        a = N.tn(nm)
        if b in a or a in b:
            return k
    return None


def fetch_site(names):
    try:
        t = urllib.request.urlopen(urllib.request.Request(N.URL, headers=N.UA), timeout=40).read().decode("utf-8", "replace")
    except Exception as e:
        print("ushl: collegecommitments.com not readable:", e)
        return None
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        cells = [H.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        if len(cells) != 6:
            continue
        _, nm, _, col, team, yr = cells
        if not re.search(r"\((USHL|NTDP)\)\s*$", team) or "," not in nm:
            continue
        last, first = [x.strip() for x in nm.split(",", 1)]
        sch = N.short_school(col)
        sch = SCH_FIX.get(sch, sch)
        if sch and yr:
            out.append({"name": first + " " + last, "first": first, "last": last, "school": sch, "year": yr, "key": key_for(team, names)})
    print("ushl: read %d USHL / NTDP commitments from collegecommitments.com" % len(out))
    return out if len(out) >= 80 else None


def fetch_chn(names):
    def get(u):
        return urllib.request.urlopen(urllib.request.Request(N.CHN + u, headers=N.UA), timeout=40).read().decode("utf-8", "replace")
    try:
        links = sorted(set(re.findall(r'href="(/news/recruits/list/[^"/]+/\d+)"', get("/news/recruits/"))))
    except Exception as e:
        print("ushl: College Hockey News not readable:", e)
        return None
    out, bad = [], 0
    for u in links:
        try:
            t = get(u)
        except Exception:
            bad += 1
            continue
        for tr in re.findall(r"<tr>(.*?)</tr>", t, re.S):
            c = [H.unescape(re.sub(r"<[^>]+>", "", x)).replace("\xa0", " ").strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
            if len(c) < 7 or "," not in c[2] or not re.fullmatch(r"\d{4}", c[1]):
                continue
            if not re.search(r"\((USHL|NTDP)\)\s*$", c[6]):
                continue
            last, first = [x.strip() for x in c[2].split(",", 1)]
            out.append({"name": first + " " + last, "first": first, "last": last, "school": N.CHN_SCHOOL.get(c[0], c[0]),
                        "year": "%s-%02d" % (c[1], (int(c[1]) + 1) % 100), "key": key_for(c[6], names)})
        time.sleep(0.3)
    print("ushl: read %d USHL / NTDP commitments from College Hockey News (%d of %d school pages failed)" % (len(out), bad, len(links)))
    return out if len(out) >= 40 and bad <= 5 else None


def pick(rows, key, first, last):
    """The row for this player: same name on this team, else the only row with that name, else same last name + first initial on this team."""
    nm = P.norm(first + " " + last)
    same = [r for r in rows if P.norm(r["name"]) == nm]
    mine = [r for r in same if r["key"] == key]
    got = mine or (same if len(same) == 1 else [])
    if not got:
        got = [r for r in rows if r["key"] == key and P.norm(r["last"]) == P.norm(last) and P.norm(r["first"])[:1] == P.norm(first)[:1]]
    return got[0] if len(got) == 1 or (got and mine) else None


def main():
    dry, clear = "--dry" in sys.argv, "--clear" in sys.argv
    src = open(U.INDEX, encoding="utf-8").read()
    m = LINE.search(src)
    if not m:
        raise SystemExit("ushl: USHL_DATA line not found")
    data = json.loads(m.group(2))
    if json.dumps(data, ensure_ascii=False, separators=(",", ":")) != m.group(2):
        raise SystemExit("ushl: USHL_DATA is not in the compact form the lineup watcher writes; not touching it")
    C = {x.group(1): x.group(2) for x in re.finditer(r'^ ([a-z_]+):\["([^"]+)"', src, re.M)}
    names = {k: C.get(k, k[5:]) for k in data}
    try:
        hand = json.load(open(N.FILE, encoding="utf-8"))
    except Exception as e:
        hand = []
        print("ushl: no hand list:", e)
    site, chn = fetch_site(names), fetch_chn(names)
    log = []
    if site is None and chn is None:
        log.append("Neither commitments site could be read; nothing changed.")
    else:
        stats = {"same": 0, "set": 0, "new": 0, "removed": 0, "kept_unlisted": 0}
        for key, t in data.items():
            for (num, first, last) in players_of(t):
                e = (t.get("p") or {}).get(str(num))
                if e is None:
                    continue
                nm = P.norm(first + " " + last)
                new, via = None, ""
                for r in hand:
                    if r.get("team") == key and P.norm(r.get("name")) == nm and (not r.get("dob") or r["dob"] == e.get("dob")):
                        new, via = r["school"] + (" · " + r["year"] if r.get("year") else ""), "hand list"
                        break
                if new is None and site is not None:
                    r = pick(site, key, first, last)
                    if r:
                        new, via = r["school"] + " · " + r["year"], "collegecommitments.com"
                if new is None and chn is not None:
                    r = pick(chn, key, first, last)
                    if r:
                        new, via = r["school"] + " · " + r["year"], "College Hockey News"
                who = "%s #%s %s %s" % (key[5:], num, first, last)
                old = e.get("ncaa")
                if new and old == new:
                    stats["same"] += 1
                elif new:
                    e["ncaa"] = new
                    stats["new" if not old else "set"] += 1
                    log.append("%s: %s -> %s  [%s]" % (who, old or "(none)", new, via))
                elif old:
                    if clear and site is not None and chn is not None:
                        del e["ncaa"]
                        stats["removed"] += 1
                        log.append("%s: %s -> removed (on neither site)" % (who, old))
                    else:
                        stats["kept_unlisted"] += 1
                        log.append("%s: keeps %s (on neither site)" % (who, old))
        unmatched = [r for r in (site or []) if r["key"] is None]
        head = "USHL NCAA commitments " + ("(dry run)" if dry else "(applied)") + ": unchanged %(same)d, new %(new)d, changed %(set)d, removed %(removed)d, kept but not on either site %(kept_unlisted)d" % stats
        log.insert(0, head)
        if unmatched:
            log.append("collegecommitments rows with no USHL team match: " + "; ".join(r["name"] for r in unmatched))
        if not dry:
            out = src[:m.start(2)] + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + src[m.end(2):]
            if out != src:
                open(U.INDEX, "w", encoding="utf-8", newline="\r\n" if b"\r\n" in open(U.INDEX, "rb").read(4096) else "\n").write(out)   # keep the page's own line endings
    text = "\n".join(log) + "\n"
    open(REPORT, "w", encoding="utf-8").write(text)
    print(text)


if __name__ == "__main__":
    main()
