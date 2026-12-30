"""The X lineup pictures in the 'poster' style: a 4:5 picture per group (Forwards, Defence, Goalies + Scratches) with a header in
the team's own colours (logo, team name, game date), coloured column tabs, a darker arena backdrop and a soft glow behind every jersey.

It reuses the real page (the same jerseys, names and captain marks a visitor sees): shots.Shooter renders the team, then
poster_shots() moves each group's rows into a fixed 730x912 css px poster (1460x1824 px at 2x) and screenshots that.

    from shots import Shooter; import poster
    with Shooter() as s: [(name, jpeg_bytes), ...] = poster.poster_shots(s, "whl_calgary", {...})
"""
import colorsys

W, H = 730, 912
GROUPS = [("forwards", "Forwards", "Defence"), ("defence", "Defence", "Goalies"), ("goalies", "Goalies", None)]


def fmt_date(d):
    """a datetime.date -> 'Dec 29th, 2026' (no weekday; the header shows it in capitals)"""
    n = d.day
    suf = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return "%s %d%s, %d" % (d.strftime("%b"), n, suf, d.year)


def _hex(h):
    h = h.lstrip("#")
    if len(h) == 3: h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _lum(c): return (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255


def _css(c): return "rgb(%d,%d,%d)" % c


def _mix(a, b, t): return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def _sat(c):
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    return s * (1 - abs(2 * l - 1))          # colourfulness: grey, near-black and near-white all score low


def team_palette(col):
    """col = [name, body, yoke, stripe1, stripe2, number, outline] from the page's C table -> (main, dark, accent) rgb tuples.
    main: the jersey colour, unless the jersey is black or grey, then the team's most colourful other colour (red for Calgary), so
    the header still reads as the team; accent: another colour of the team (gold for Calgary), else white, for the date and the rules."""
    cols = [_hex(c) for c in col[1:] if len(c) in (4, 7)] if col else []
    body = cols[0] if cols else (31, 43, 96)
    main = body
    if _lum(body) < 0.10 or _sat(body) < 0.18:                 # black, near-black or grey jersey
        cand = sorted([c for c in cols[1:] if _sat(c) >= 0.22 and 0.10 < _lum(c) < 0.75], key=_sat, reverse=True)
        main = cand[0] if cand else _mix(body, (255, 255, 255), 0.25)
    orig = main
    # always on the dark side: deep, muted team colours that frame the jerseys instead of competing with them
    main = _mix(main, (0, 0, 0), 0.62 if _lum(main) > 0.55 else 0.42)
    dark = _mix(main, (0, 0, 0), 0.50)
    accent = (255, 255, 255)
    cand = sorted([c for c in cols if _hex_dist(c, orig) > 30 and _hue_gap(c, orig) > 20 and _sat(c) >= 0.2 and _lum(c) > 0.18], key=_sat, reverse=True)
    if cand:
        accent = cand[0]
        if _lum(accent) < 0.55: accent = _mix(accent, (255, 255, 255), 0.40)   # a darker gold or tan: lift it so it shows on the dark header
    return main, dark, accent


def _hue_gap(a, b):
    ha = colorsys.rgb_to_hls(*(v / 255 for v in a))[0] * 360
    hb = colorsys.rgb_to_hls(*(v / 255 for v in b))[0] * 360
    d = abs(ha - hb) % 360
    return min(d, 360 - d)


def _hex_dist(a, b): return sum(abs(a[i] - b[i]) for i in range(3)) / 3


CSS = """
@import url("https://fonts.googleapis.com/css2?family=Anton&family=Roboto+Condensed:wght@700&display=swap");
html,body{margin:0!important;padding:0!important;background:#05080d!important}
body>*:not(#tsh-poster){display:none!important}
#tsh-poster{position:fixed;left:0;top:0;width:%(W)dpx;height:%(H)dpx;overflow:hidden;display:flex!important;flex-direction:column;
  font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#fff;background:#0a1018;
  --main:%(main)s;--dark:%(dark)s;--accent:%(accent)s}
#tsh-poster .bg{position:absolute;inset:-12px;background:var(--bgurl) center 38%%/cover no-repeat;filter:blur(2px) brightness(.58) saturate(.9);z-index:0}
#tsh-poster .bgv{position:absolute;inset:0;z-index:0;background:radial-gradient(ellipse at 50%% 42%%,rgba(0,0,0,0) 0,rgba(0,0,0,.38) 100%%)}
#tsh-poster .hd{position:relative;z-index:2;height:82px;flex:none;display:flex;align-items:center;gap:16px;padding:0 22px;
  background:linear-gradient(180deg,var(--main) 0,var(--dark) 100%%);border-top:3px solid var(--accent);border-bottom:3px solid var(--accent);box-shadow:0 4px 18px rgba(0,0,0,.55)}
#tsh-poster .hd img{height:62px;width:auto;max-width:96px;object-fit:contain;filter:drop-shadow(0 2px 3px rgba(0,0,0,.6))}
#tsh-poster .hd .tn{font:400 46px/1 Anton,"Roboto Condensed","Arial Narrow",Impact,sans-serif;letter-spacing:.5px;text-transform:uppercase;white-space:nowrap;text-shadow:0 2px 4px rgba(0,0,0,.5)}
#tsh-poster .hd .sep{width:2px;height:34px;background:var(--accent);opacity:.55}
#tsh-poster .hd .dt{font:700 19.2px/1 "Roboto Condensed","Arial Narrow",system-ui,sans-serif;letter-spacing:1px;text-transform:uppercase;color:var(--accent);opacity:.92;white-space:nowrap}
#tsh-poster .hd .gp{margin-left:auto;font:700 15px/1 system-ui,sans-serif;letter-spacing:1.5px;text-transform:uppercase;color:#fff;opacity:.85;white-space:nowrap}
#tsh-poster .bd{position:relative;z-index:1;flex:1;min-height:0;padding:14px 18px 8px;display:flex;flex-direction:column;justify-content:space-evenly}
#tsh-poster .bd .zoomer{display:flex;flex-direction:column;justify-content:space-evenly;flex:1}
#tsh-poster .sec{background:linear-gradient(180deg,var(--main),var(--dark));color:#fff;text-align:center;font:700 19px/1 system-ui,sans-serif;letter-spacing:2px;text-transform:uppercase;
  padding:9px 8px;margin:10px 0 8px;border-radius:5px;border-bottom:1px solid var(--accent)}
#tsh-poster .cols{display:flex;justify-content:space-around;gap:2px;margin:0 0 16px}
#tsh-poster .ch{flex:1;max-width:236px;margin:0 6px;text-align:center;background:var(--main);color:#fff;font:600 19px/1 system-ui,sans-serif;letter-spacing:1px;
  padding:9px 0;border-radius:3px;border-bottom:1px solid var(--accent);box-shadow:0 2px 8px rgba(0,0,0,.45)}
#tsh-poster .row{display:flex;justify-content:space-around;align-items:flex-start;gap:2px;margin:0 0 2px}
#tsh-poster .p{flex:1;max-width:none;min-width:0;text-align:center;position:relative}
#tsh-poster .p::before{content:"";position:absolute;left:50%%;top:42%%;width:188px;height:150px;transform:translate(-50%%,-50%%);z-index:0;
  background:radial-gradient(ellipse at center,rgba(255,255,255,.34) 0,rgba(255,255,255,.14) 42%%,rgba(255,255,255,0) 72%%);pointer-events:none}
#tsh-poster .p>*{position:relative;z-index:1}
#tsh-poster .p svg{width:100%%;max-width:%(jw)dpx;height:auto;display:block;margin:0 auto;filter:drop-shadow(0 3px 5px rgba(0,0,0,.6))}
#tsh-poster .p .nm{white-space:nowrap;overflow:visible;text-transform:uppercase;font-weight:700;color:#fff;letter-spacing:.2px;text-shadow:0 1px 3px rgba(0,0,0,.95),0 0 2px rgba(0,0,0,.9);margin-top:13px;line-height:1.2}
#tsh-poster .ft{position:relative;z-index:2;flex:none;text-align:center;font:600 13px/1 system-ui,sans-serif;letter-spacing:1.3px;color:rgba(255,255,255,.72);padding:0 0 9px;text-shadow:0 1px 2px #000}
"""

JS_BUILD = """
([a, b, hd, css, bgurl]) => {
  const out = document.getElementById('out');
  const kids = [...out.children];
  const find = t => kids.find(e => e.classList.contains('sec') && e.textContent.trim().toLowerCase() === t.toLowerCase());
  const s = find(a); if (!s) return null;
  const e = b ? find(b) : null;
  const grp = kids.slice(kids.indexOf(s), e ? kids.indexOf(e) : kids.length);
  const old = document.getElementById('tsh-poster'); if (old) old.remove();
  let st = document.getElementById('tsh-poster-css'); if (!st) { st = document.createElement('style'); st.id = 'tsh-poster-css'; document.head.appendChild(st); }
  st.textContent = css;
  const P = document.createElement('div'); P.id = 'tsh-poster'; P.style.setProperty('--bgurl', 'url("' + bgurl + '")');
  P.innerHTML = '<div class="bg"></div><div class="bgv"></div><div class="hd"><img alt=""><div class="tn"></div><div class="sep"></div><div class="dt"></div></div><div class="bd"><div class="zoomer"></div></div>';
  P.querySelector('.hd img').src = hd.logo;
  P.querySelector('.tn').textContent = hd.team;
  P.querySelector('.dt').textContent = hd.date;
  document.body.appendChild(P);
  const z = P.querySelector('.zoomer');
  for (const el of grp) {
    if (el === s && a.toLowerCase() !== 'goalies') continue;     // the LW / C / RW (LD / RD) tabs say it already; Goalies keeps no bar either, its Starter / Backup tabs do
    z.appendChild(el);
  }
  return true;
}
"""

JS_FIT = """
() => {
  const P = document.getElementById('tsh-poster'), bd = P.querySelector('.bd'), z = P.querySelector('.zoomer');
  // names: as big as the cell allows (up to 22px), each one shrunk only as far as it needs; a very long one wraps onto two lines
  const names = [...P.querySelectorAll('.p .nm')];
  const cells = [...P.querySelectorAll('.p')];
  const cell = Math.min(...cells.map(p => p.getBoundingClientRect().width)) - 16;
  const sizes = [];
  names.forEach(n => {
    n.style.whiteSpace = 'nowrap'; let s = 22; n.style.fontSize = s + 'px';
    while (s > 15 && n.scrollWidth > cell) { s -= 0.5; n.style.fontSize = s + 'px'; }
    if (n.scrollWidth > cell) { n.style.whiteSpace = 'normal'; n.style.fontSize = '18px'; n.style.lineHeight = '1.1'; }
    sizes.push(s);
  });
  // too tall (a fifth forward line, many scratches): shrink everything evenly instead of cutting it off
  z.style.zoom = 1;
  const avail = bd.clientHeight - 22, need = z.scrollHeight;
  if (need > avail) z.style.zoom = Math.max(0.55, avail / need);
  return [sizes, cell, avail, need, z.style.zoom];
}
"""


JERSEY_W = {"forwards": 148, "defence": 200, "goalies": 176}


def poster_shots(shooter, key, head, col):
    """shooter: an open shots.Shooter. head: {"team","date","tag"}; col: the team's colour row. -> [(name, jpeg_bytes)]."""
    p = shooter.page
    main, dark, accent = team_palette(col)
    p.set_viewport_size({"width": W, "height": H})
    p.evaluate("(k)=>render(k)", key)
    p.evaluate("document.fonts.ready.then(()=>1)")
    p.wait_for_function("(()=>{const b=document.getElementById('bgimg');return !b||b.complete})()")
    p.wait_for_timeout(1500)
    logo = p.evaluate("(()=>{const i=document.getElementById('teamLogo');return i?i.src:''})()")
    bgurl = p.evaluate("(()=>{const b=document.getElementById('bgimg');return b?b.src:''})()")
    head = dict(head, logo=logo)
    out = []
    for name, a, b in GROUPS:
        # the page is re-rendered for each group because building a poster moves the rows out of the page
        p.evaluate("(k)=>render(k)", key)
        p.wait_for_timeout(900)
        css = CSS % {"W": W, "H": H, "main": _css(main), "dark": _css(dark), "accent": _css(accent), "jw": JERSEY_W[name]}
        ok = p.evaluate(JS_BUILD, [a, b, head, css, bgurl])
        if not ok: continue
        p.wait_for_timeout(500)
        try:   # the posting machine has no Anton / Roboto Condensed installed; the CSS @import fetches them, so wait for them
            p.evaluate("Promise.all([document.fonts.load('46px Anton'),document.fonts.load('700 19px \"Roboto Condensed\"')]).then(()=>1)")
        except Exception: pass
        p.evaluate(JS_FIT)
        p.wait_for_timeout(300)
        out.append((name, p.screenshot(type="jpeg", quality=90, clip={"x": 0, "y": 0, "width": W, "height": H})))
    return out
