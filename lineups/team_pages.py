"""Team pages that Google can index: /<league>/<team>/ (written by og_cards.py --pages).

Each page is a real page about one team: heading, last game, the jersey lineup picture, a button into the
full site (/?team=key), the lines written out as text, and links to the league's other team pages. Nobody is
sent away automatically, so Google indexes the page itself (it used to see an instant redirect to the home page).
Visitors from X, shared links and bookmarks still go to /?team=key as before; only search results land here.
"""
import html, re

# Teams whose page turns into the full site in place for visitors (same address, same content Google reads).
# Tested on Sudbury first, then switched on for every team (Dec 17, 2026). LIVE_ALL = False goes back to the LIVE set only.
LIVE = {"sudbury"}
LIVE_ALL = True

LIVE_JS = """<script>
(function () {
  /* Load the full Top Six Hockey site right here, on this team, without leaving this address.
     Google reads the same page (the text above is the same lineup), so nothing is hidden from it.
     ?static=1 shows the plain page. If the site can't load, the plain page stays. */
  var KEY = %s, URL = %s, TITLE = %s, DESC = %s, root = document.documentElement;
  function show() { root.classList.remove("tsload"); }
  if (!window.fetch || /[?&]static=1/.test(location.search)) { show(); return; }
  var t = setTimeout(show, 8000);
  fetch("/index.html").then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (h) {
    clearTimeout(t);
    var esc = function (s) { return s.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;"); };
    var m0 = /<title>([\\s\\S]*?)<\\/title>/i.exec(h), orig = (m0 ? m0[1] : "Top Six Hockey").replace(/&amp;/g, "&");
    /* once the visitor switches to another team, the tab title goes back to the site's usual one */
    var back = "<script>(function(){var iv=setInterval(function(){try{if(typeof curKey!==\\"undefined\\"&&curKey&&curKey!==" + JSON.stringify(KEY) + "){document.title=" + JSON.stringify(orig).replace(/</g, "\\\\u003c") + ";clearInterval(iv);}}catch(e){}},1000);})();<\\/script>";
    h = h.replace(/<\\/body>(?![\\s\\S]*<\\/body>)/i, back + "</body>");
    h = h.replace(/<head>/i, '<head><base href="/">')
         .replace(/<link rel="canonical"[^>]*>/i, '<link rel="canonical" href="' + URL + '">')
         .replace(/<title>[\\s\\S]*?<\\/title>/i, "<title>" + esc(TITLE) + "</title>")
         .replace(/<meta name="description"[^>]*>/i, '<meta name="description" content="' + esc(DESC) + '">');
    if (!/[?&]team=/.test(location.search))
      history.replaceState(null, "", location.pathname + (location.search ? location.search + "&" : "?") + "team=" + KEY + location.hash);
    document.open(); document.write(h); document.close();
  }).catch(show);
})();
</script>
"""

LG_LABEL = {"ohl": "OHL", "whl": "WHL", "qmjhl": "QMJHL", "pwhl": "PWHL", "ushl": "USHL", "ncaa": "NCAA", "wjc": "World Juniors"}

CSS = """:root{--bg:#0b1220;--card:#121b2f;--line:#22304d;--mut:#9aa6bf;--gold:#f2b705;--team:%s}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:#fff;font:16px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:inherit}
.wrap{max-width:980px;margin:0 auto;padding:18px 16px 40px}
header{display:flex;align-items:center;gap:12px;padding-bottom:14px;border-bottom:1px solid var(--line)}
header img{width:46px;height:46px}
header .brand{font-weight:800;font-size:20px;letter-spacing:.2px;text-decoration:none}
header nav{margin-left:auto;font-size:14px;color:var(--mut)}
.crumbs{font-size:13px;color:var(--mut);margin:16px 0 4px}
.crumbs a{text-decoration:none;color:var(--mut)}
h1{font-size:30px;line-height:1.15;margin:4px 0 6px;border-left:6px solid var(--team);padding-left:12px}
.game{color:var(--mut);margin:0 0 16px;padding-left:18px}
.game b{color:#fff}
.hero{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden}
.hero img{display:block;width:100%%;height:auto}
.cta{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:14px 16px}
.btn{display:inline-block;background:var(--gold);color:#111;font-weight:800;text-decoration:none;padding:12px 20px;border-radius:999px}
.btn2{display:inline-block;border:1px solid var(--line);color:#fff;text-decoration:none;padding:11px 18px;border-radius:999px;font-weight:600}
.cta span{color:var(--mut);font-size:14px}
h2{font-size:20px;margin:28px 0 10px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.grid.d{grid-template-columns:repeat(2,1fr)}
.hd{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--mut);text-align:center;padding:4px 0}
.pl{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:9px 10px;display:flex;gap:8px;align-items:baseline;min-width:0}
.pl.e{background:transparent;border-color:transparent}
.pl .n{color:var(--gold);font-weight:800;min-width:26px;text-align:right}
.pl .nm{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ln{font-size:12px;color:var(--mut);margin:10px 0 4px}
.cap{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;border-radius:50%%;font-size:11px;font-weight:800;color:#111;margin-left:4px;vertical-align:1px}
.cap.c{background:var(--gold)}.cap.a{background:#c9ced6}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chips .pl{flex:0 1 auto}
.more{columns:2;column-gap:24px;font-size:15px;padding:0;margin:0;list-style:none}
.more li{margin:0 0 6px}
.more a{color:#cfd7e6;text-decoration:none}
.more a:hover{color:var(--gold)}
.note{color:var(--mut);font-size:13px;margin-top:30px;border-top:1px solid var(--line);padding-top:14px}
@media(max-width:600px){h1{font-size:24px}.more{columns:1}.pl{padding:8px 7px;font-size:14px}.pl .n{min-width:22px}header nav{display:none}}"""

HEAD = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{name} Line Combinations | Top Six Hockey</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/logo.webp?v=2">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Top Six Hockey">
<meta property="og:title" content="{name} lineup | Top Six Hockey">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@TopSixHockey6">
<meta name="twitter:title" content="{name} lineup | Top Six Hockey">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{img}">
<script type="application/ld+json">{ld}</script>
<style>{css}</style>
{live_head}</head>
<body>
<div class="wrap">
"""

E = html.escape


def _pl(p, cap):
    """one player tile; p = [number, first, last] (or None / "h" for an empty spot)"""
    if not isinstance(p, list) or len(p) < 3:
        return '<div class="pl e"></div>'
    n, first, last = p[0], p[1] or "", p[2] or ""
    c = (cap or {}).get(str(n), "")
    mark = ' <span class="cap %s">%s</span>' % (c.lower(), c) if c in ("C", "A") else ""
    num = "" if n in (None, 0, "0", "") else E(str(n))
    return '<div class="pl"><span class="n">%s</span><span class="nm">%s%s</span></div>' % (num, E(("%s %s" % (first, last)).strip()), mark)


def _rows(groups, cap, label, cls=""):
    out = []
    i = 0
    for g in groups or []:
        cells = [q for q in g if q != "h"] if isinstance(g, list) else []
        if not cells:
            continue
        i += 1
        if not cls and len(cells) < 3:                # a two-forward line: keep LW / C / RW columns
            cells = cells + [None] * (3 - len(cells))
        if cls and len(cells) < 2:
            cells = cells + [None]
        out.append('<div class="ln">%s %d</div>\n<div class="grid%s">%s</div>' % (label, i, " " + cls if cls else "", "".join(_pl(q, cap) for q in cells)))
    return "\n".join(out)


def _game(raw):
    raw = raw or ""
    m = re.match(r"\s*(.*?)<b>(.*?)</b>(.*)$", raw)
    if m:
        return '%s<b>%s</b>%s' % (E(re.sub(r"<[^>]+>", "", m.group(1))), E(re.sub(r"<[^>]+>", "", m.group(2))), E(re.sub(r"<[^>]+>", "", m.group(3))))
    return E(re.sub(r"<[^>]+>", "", raw))


def render(t, teams, url, img, desc, site="https://topsixhockey.ca", fallback_img=None):
    """t: team from og_cards.load() (with "e" lines, "cap" captains, "game_html"); img: lineup picture URL or None."""
    lg, name, key = t["lg"], t["name"], t["key"]
    e, cap = t.get("e") or {}, t.get("cap") or {}
    label = LG_LABEL.get(lg, lg.upper())
    col = (t.get("colors") or ["#f2b705"])[0]
    if col.lower() in ("#0b1220", "#000000", "#000", "#111111", "#111"):
        col = "#f2b705"
    full = "/?team=%s" % key
    live = LIVE_ALL or key in LIVE
    live_head = ('<script>document.documentElement.className += " tsload";</script>\n'
                 '<style>html.tsload body{visibility:hidden}html.tsload{background:#0b1220}</style>\n') if live else ""
    ld = ('{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":['
          '{"@type":"ListItem","position":1,"name":"Top Six Hockey","item":"%s/"},'
          '{"@type":"ListItem","position":2,"name":"%s","item":"%s"}]}') % (site, name.replace('"', ""), url)
    h = [HEAD.format(name=E(name), desc=E(desc, quote=True), url=url, img=img or fallback_img or site + "/image.jpg", ld=ld, css=CSS % col, live_head=live_head)]
    h.append('<header>\n  <img src="/logo.webp?v=2" alt="Top Six Hockey logo" width="46" height="46">\n'
             '  <a class="brand" href="/">Top Six Hockey</a>\n  <nav>OHL · WHL · QMJHL · USHL · NCAA · PWHL</nav>\n</header>\n')
    h.append('<div class="crumbs"><a href="/">Home</a> › %s › %s</div>\n' % (label, E(name)))
    h.append('<h1>%s Line Combinations</h1>\n' % E(name))
    if t.get("game_html") or t.get("game"):
        h.append('<p class="game">%s</p>\n' % _game(t.get("game_html") or t.get("game")))
    h.append('<div class="hero">\n')
    if img:
        h.append('  <img src="%s" alt="%s lineup with jerseys: forwards, defence, goalies and scratches" width="1200" height="630">\n' % (img, E(name, quote=True)))
    h.append('  <div class="cta">\n    <a class="btn" href="%s">Open the full lineup →</a>\n'
             '    <a class="btn2" href="%s">Player stats &amp; message board</a>\n'
             '    <span>Live score, player pop-ups and past seasons are on the full lineup page.</span>\n  </div>\n</div>\n' % (full, full))
    if e.get("F"):
        h.append('<h2>Forwards</h2>\n<div class="grid"><div class="hd">LW</div><div class="hd">C</div><div class="hd">RW</div></div>\n')
        h.append(_rows(e["F"], cap, "Line") + "\n")
    if e.get("D"):
        h.append('<h2>Defence</h2>\n<div class="grid d"><div class="hd">LD</div><div class="hd">RD</div></div>\n')
        h.append(_rows(e["D"], cap, "Pair", "d") + "\n")
    G = [g for g in (e.get("G") or []) if isinstance(g, list)]
    if G:
        h.append('<h2>Goalies</h2>\n<div class="grid d"><div class="hd">Starter</div><div class="hd">Backup</div></div>\n')
        h.append('<div class="grid d">%s</div>\n' % "".join(_pl(q, cap) for q in (G[:2] if len(G) >= 2 else G + [None])))
        if len(G) > 2:
            h.append('<div class="grid d" style="margin-top:8px">%s</div>\n' % "".join(_pl(q, cap) for q in G[2:] + [None]))
    S = [q for q in (e.get("S") or []) if isinstance(q, list)]
    h.append('<h2>Scratches</h2>\n')
    h.append('<div class="chips">%s</div>\n' % "".join(_pl(q, cap) for q in S) if S else '<p class="note" style="border:0;margin:0;padding:0">Not listed for this game.</p>\n')
    others = sorted((o for o in teams.values() if o["lg"] == lg and o["key"] != key), key=lambda o: o["name"])
    if others:
        h.append('<h2>Other %s line combinations</h2>\n<ul class="more">\n' % label)
        h.append("".join('  <li><a href="/%s/%s/">%s lines</a></li>\n' % (o["lg"], o["slug"][len(o["lg"]) + 1:], E(o["name"])) for o in others))
        h.append("</ul>\n")
    h.append('<p class="note">The %s lines are updated for every game. Top Six Hockey shows the most recent lineup for every OHL, WHL, QMJHL, USHL, NCAA and PWHL team. '
             '<a href="%s" style="color:var(--gold)">See the full %s lineup</a>.</p>\n</div>\n' % (E(name), full, E(name)))
    if live:
        import json as _j
        h.append(LIVE_JS % (_j.dumps(key), _j.dumps(url), _j.dumps("%s Line Combinations | Top Six Hockey" % name), _j.dumps(desc)))
    h.append("</body></html>\n")
    return "".join(h)
