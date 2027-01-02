"""The X lineup pictures in the 'poster' style: a 4:5 picture per group (Forwards, Defence, Goalies + Scratches) with a header in
the team's own colours (logo, team name, game date), coloured column tabs, a darker arena backdrop and a soft glow behind every jersey.

It reuses the real page (the same jerseys, names and captain marks a visitor sees): shots.Shooter renders the team, then
poster_shots() moves each group's rows into a fixed 730x912 css px poster (1460x1824 px at 2x) and screenshots that.

    from shots import Shooter; import poster
    with Shooter() as s: [(name, jpeg_bytes), ...] = poster.poster_shots(s, "whl_calgary", {...})
"""
import colorsys

W, H = 730, 912
GROUPS = [("forwards", "Forwards", "Defence"), ("defence", "Defence", "Goalies"), ("goalies", "Goalies", None), ("scratches", "Scratches", None)]
MAX_SCRATCH_ON_GOALIES = [3, 9]   # more scratches than this get a fourth picture of their own: [with Extra Forward/Defence, without]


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


TRUE_RED = (206, 17, 38)


def _light(c): return colorsys.rgb_to_hls(*(v / 255 for v in c))[1]


def _redish(c):
    """A red, or a pink (a lightened red): never shown as pink on the posts, always as a true red."""
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    h *= 360
    return s > 0.3 and (h >= 320 or h <= 15)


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
    body_h = colorsys.rgb_to_hls(*(v / 255 for v in body))[0] * 360
    navy = _lum(body) < 0.20 and 190 <= body_h <= 260 and body[2] - body[0] >= 25
    h_main = colorsys.rgb_to_hls(*(v / 255 for v in main))[0] * 360
    gold_on_black = (not navy) and (_lum(body) < 0.10 or _sat(body) < 0.18) and 25 <= h_main <= 62 and _lum(main) < 0.8
    if navy: main = body                                     # a navy jersey: navy bar (not the muddy brown its orange makes when darkened)
    orig = main
    # always on the dark side: deep, muted team colours that frame the jerseys instead of competing with them
    main = _mix(main, (0, 0, 0), 0.62 if _lum(main) > 0.55 else 0.42)
    dark = _mix(main, (0, 0, 0), 0.50)
    accent = (255, 255, 255)
    cand = sorted([c for c in cols if _hex_dist(c, orig) > 30 and _hue_gap(c, orig) > 20 and _sat(c) >= 0.2 and _lum(c) > 0.18], key=_sat, reverse=True)
    if cand:
        accent = cand[0]
        if _redish(accent): accent = accent if _light(accent) <= 0.55 else TRUE_RED   # red stays a true red: lightening it turns it pink
        elif _lum(accent) < 0.55: accent = _mix(accent, (255, 255, 255), 0.40)   # a darker gold or tan: lift it so it shows on the dark header
    if gold_on_black:                      # gold or brown on a black jersey darkens to mud: black bar with a gold line instead
        main = BLACK; dark = _mix(main, (0, 0, 0), 0.50)
        accent = orig if _lum(orig) >= 0.55 else _mix(orig, (255, 255, 255), 0.35)
    h, l, sa = colorsys.rgb_to_hls(*(v / 255 for v in accent))
    if (h * 360 >= 340 or h * 360 <= 18) and sa > 0.25 and accent != WHITE and (l > 0.52 or sa < 0.7):
        accent = RED                       # a red lifted toward white looks pink: always use a true red instead
    ov = PALETTE_OVERRIDES.get(col[0] if col else "")
    if ov:
        if "main" in ov: main = ov["main"]; dark = _mix(main, (0, 0, 0), 0.50)
        if "accent" in ov: accent = ov["accent"]
    return main, dark, accent


# hand-picked bars where the automatic choice looked wrong (keyed by the name in the page's colour table).
BLACK = (28, 28, 28)
WHITE = (255, 255, 255)
RED = (214, 38, 56)
PALETTE_OVERRIDES = {
    "Sweden": {"main": BLACK, "accent": (254, 204, 0)},          # black bars, yellow line
    "Germany": {"main": BLACK, "accent": (255, 206, 0)},         # black bars, yellow line
    "United States": {"accent": WHITE},                           # white line (the automatic red looked pink)
    "USA": {"accent": WHITE},
    "Czechia": {"accent": WHITE},                                 # white line (the blue one was dark-on-dark)
    "Norway": {"accent": WHITE},
    "Newfoundland Regiment": {"accent": RED},
    "Halifax Mooseheads": {"accent": RED},
    "Shawinigan Cataractes": {"main": (27, 58, 45), "accent": (248, 168, 28)},   # green bar, gold line (a darkened gold was brown)
    "Rouyn-Noranda Huskies": {"main": (34, 34, 37), "accent": RED},   # grey-black bars, red line (owner, Dec 31)
    "Chicoutimi Saguenéens": {"main": (11, 35, 89)},                  # the same blue bar as the Brampton Steelheads (owner, Dec 31)
    "Medicine Hat Tigers": {"main": (196, 84, 12)},                  # brighter orange bar (owner, Dec 31)
    "Moncton Wildcats": {"accent": (22,38,112)},                      # dark blue line (owner, Dec 31)
    "London Knights": {"accent": WHITE},                             # white line (owner, Dec 31)
    "Prince George Cougars": {"accent": (255, 199, 44)},             # yellow line (as on the jersey stripes)
    "Victoria Royals": {"main": (26, 40, 125)},                      # deep royal blue bar (the blue of the jersey stripes; the colour table only has black and white)
    "San Jose Sea Lions": {"main": (18, 50, 105)},                   # dark blue bar (the table navy read as black), orange line kept
    "Portland Winterhawks": {"accent": (206, 17, 38)},               # red line (as on the jersey stripes)
    "Spokane Chiefs": {"accent": (29, 63, 143)},                     # dark blue line (the jersey blue; the lifted version looked lavender)
    "Kamloops Blazers": {"accent": (226, 92, 18)},                   # darker orange line (the lifted version looked peach)
    "Brown Bears": {"main": (40, 31, 29), "accent": (206, 17, 38)},   # the jersey's grey-black bar, red line
    "Seattle Thunderbirds": {"accent": (0, 122, 64)},                # darker green line (the jersey green; the lifted version looked sage)
    "Bowling Green Falcons": {"accent": (224, 82, 14)},              # deep orange line (the jersey orange)
    "Maine Black Bears": {"accent": (141, 188, 234)},                # the jersey's light blue line
}


def team_stripes(col, accent):
    """The line colour at the edges of the bars: one colour only. A dark one would sit dark-on-dark against the bar, so it becomes white."""
    ov = PALETTE_OVERRIDES.get(col[0] if col else "")
    if ov and "accent" in ov: return [ov["accent"]]   # a hand-picked line colour is used as is, even a dark one (Spokane dark blue)
    if _redish(accent): return [accent if _light(accent) <= 0.55 else TRUE_RED]   # red, never pink
    return [accent] if _lum(accent) >= 0.35 else [WHITE]


def accent_text(stripes):
    """Colour of the date (and the divider beside it): always white, whatever the team colours."""
    return WHITE


def stripe_css(stripes):
    """Edge lines of the header, the section bars and the tabs. One colour only, so nothing extra is needed."""
    return ""


def _hue_gap(a, b):
    ha = colorsys.rgb_to_hls(*(v / 255 for v in a))[0] * 360
    hb = colorsys.rgb_to_hls(*(v / 255 for v in b))[0] * 360
    d = abs(ha - hb) % 360
    return min(d, 360 - d)


def jersey_look(col):
    """(rim filter, glow strengths) for the jerseys. Every jersey gets the thin light edge and the glow behind it; the edge is a little
    stronger on dark jerseys (black, navy, maroon), where it keeps the outline from sinking into the dark arena."""
    body = _hex(col[1]) if col and len(col) > 1 and len(col[1]) in (4, 7) else (128, 128, 128)
    d = _lum(body)
    k = 1.0 if d < 0.16 else (0.75 if d < 0.45 else 0.55)
    return ("drop-shadow(0 0 1.2px rgba(255,255,255,%.2f)) drop-shadow(0 0 2.5px rgba(255,255,255,%.2f)) drop-shadow(0 0 14px rgba(255,255,255,%.2f))" % (0.95 * k, 0.55 * k, 0.30 * k),
            ".50", ".22")


def _hex_dist(a, b): return sum(abs(a[i] - b[i]) for i in range(3)) / 3


CSS = """
@import url("https://fonts.googleapis.com/css2?family=Anton&family=Roboto+Condensed:wght@700&display=swap");
html,body{margin:0!important;padding:0!important;background:#05080d!important}
body>*:not(#tsh-poster){display:none!important}
#tsh-poster{position:fixed;left:0;top:0;width:%(W)dpx;height:%(H)dpx;overflow:hidden;display:flex!important;flex-direction:column;
  font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#fff;background:#0a1018;
  --main:%(main)s;--dark:%(dark)s;--accent:%(accent)s;--atext:%(atext)s}
#tsh-poster .bg{position:absolute;inset:-12px;background:var(--bgurl) center 38%%/cover no-repeat;filter:blur(2px) brightness(.58) saturate(.9);z-index:0}
#tsh-poster .bgv{position:absolute;inset:0;z-index:0;background:radial-gradient(ellipse at 50%% 42%%,rgba(0,0,0,0) 0,rgba(0,0,0,.38) 100%%)}
#tsh-poster .hd{position:relative;z-index:2;height:82px;flex:none;display:flex;align-items:center;justify-content:center;gap:16px;padding:0 22px;
  background:linear-gradient(180deg,var(--main) 0,var(--dark) 100%%);border-top:3px solid var(--accent);border-bottom:3px solid var(--accent);box-shadow:0 4px 18px rgba(0,0,0,.55)}
#tsh-poster .hd img{height:62px;width:auto;max-width:96px;object-fit:contain;filter:drop-shadow(0 2px 3px rgba(0,0,0,.6))}
#tsh-poster .hd img.flag{height:46px;width:69px;max-width:none;object-fit:fill;border-radius:3px;box-shadow:0 0 0 1px rgba(255,255,255,.35),0 2px 5px rgba(0,0,0,.6);filter:none}
#tsh-poster .hd .tn{font:400 46px/1 Anton,"Roboto Condensed","Arial Narrow",Impact,sans-serif;letter-spacing:.5px;text-transform:uppercase;white-space:nowrap;text-shadow:0 2px 4px rgba(0,0,0,.5)}
#tsh-poster .hd .sep{width:2px;height:34px;background:var(--atext);opacity:.55}
#tsh-poster .hd .dt{font:700 19.2px/1 "Roboto Condensed","Arial Narrow",system-ui,sans-serif;letter-spacing:1px;text-transform:uppercase;color:var(--atext);white-space:nowrap}
#tsh-poster .hd .gp{margin-left:auto;font:700 15px/1 system-ui,sans-serif;letter-spacing:1.5px;text-transform:uppercase;color:#fff;opacity:.85;white-space:nowrap}
#tsh-poster .bd{position:relative;z-index:1;flex:1;min-height:0;padding:14px 18px 8px;display:flex;flex-direction:column;justify-content:space-evenly}
#tsh-poster .bd .zoomer{display:flex;flex-direction:column;justify-content:space-evenly;flex:1}
#tsh-poster .sec{background:linear-gradient(180deg,var(--main),var(--dark));color:#fff;text-align:center;font:700 19px/1 system-ui,sans-serif;letter-spacing:2px;text-transform:uppercase;
  padding:9px 8px;margin:10px 0 8px;border-radius:5px;border-bottom:2px solid var(--accent)}
#tsh-poster .cols{display:flex;justify-content:space-around;gap:2px;margin:0 0 16px}
#tsh-poster .ch{flex:1;max-width:236px;margin:0 6px;text-align:center;background:var(--main);color:#fff;font:600 19px/1 system-ui,sans-serif;letter-spacing:1px;
  padding:9px 0;border-radius:3px;border-bottom:2px solid var(--accent);box-shadow:0 2px 8px rgba(0,0,0,.45)}
#tsh-poster .row{display:flex;justify-content:space-around;align-items:flex-start;gap:2px;margin:0 0 2px}
#tsh-poster .p{flex:1;max-width:none;min-width:0;text-align:center;position:relative}
#tsh-poster .p::before{content:"";position:absolute;left:50%%;top:42%%;width:188px;height:150px;transform:translate(-50%%,-50%%);z-index:0;
  background:radial-gradient(ellipse at center,rgba(255,255,255,%(g1)s) 0,rgba(255,255,255,%(g2)s) 42%%,rgba(255,255,255,0) 72%%);pointer-events:none}
#tsh-poster .p>*{position:relative;z-index:1}
#tsh-poster .p svg{width:100%%;max-width:%(jw)dpx;height:auto;display:block;margin:0 auto;filter:%(rim)s drop-shadow(0 3px 5px rgba(0,0,0,.6))}
#tsh-poster .p .nm svg{width:1.2em;height:1.2em;max-width:none;display:inline-block;margin:0 0 0 4px;vertical-align:-.22em;filter:none}
#tsh-poster .p .nm{white-space:nowrap;overflow:visible;text-transform:uppercase;font-weight:700;color:#fff;letter-spacing:.2px;text-shadow:0 1px 3px rgba(0,0,0,.95),0 0 2px rgba(0,0,0,.9);margin-top:13px;line-height:1.2}
#tsh-poster .p.ph::before{display:none}
#tsh-poster .hd img.mk{max-width:none;flex:none;height:60px;width:auto;opacity:1;filter:drop-shadow(0 0 1px rgba(255,255,255,.55)) drop-shadow(0 2px 4px rgba(0,0,0,.55))}
#tsh-poster .hd img.mk.hdr{margin-left:4px}
#tsh-poster .ft{position:relative;z-index:2;flex:none;text-align:center;font:600 13px/1 system-ui,sans-serif;letter-spacing:1.3px;color:rgba(255,255,255,.72);padding:0 0 9px;text-shadow:0 1px 2px #000}
#tsh-poster .cols.g3,#tsh-poster .row.g3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2px;justify-content:normal}
#tsh-poster .row.g3 .p:nth-child(1){grid-column:1}
#tsh-poster .row.g3 .p:nth-child(2){grid-column:2}
#tsh-poster .row.g3 .p:nth-child(3){grid-column:3}
#tsh-poster .cols.g3 .ch{max-width:none;min-width:0;margin:0 6px}
#tsh-poster .cols.g3 .ch.st{grid-column:1}
#tsh-poster .cols.g3 .ch.bk{grid-column:2 / span 2}
#tsh-poster .row.fw2{justify-content:center;gap:0}
#tsh-poster .row.fw2 .p{flex:0 0 33.333%%;max-width:none}
#tsh-poster .row.fw2 .p.ph{display:none}
%(extra)s"""

JS_BUILD = """
([a, b, hd, css, bgurl, SPACER, WJC, MAXS]) => {
  const out = document.getElementById('out');
  const kids = [...out.children];
  const find = t => kids.find(e => e.classList.contains('sec') && e.textContent.trim().toLowerCase() === t.toLowerCase());
  const s = find(a); if (!s) return null;
  const e = b ? find(b) : null;
  let grp = kids.slice(kids.indexOf(s), e ? kids.indexOf(e) : kids.length);
  // every league: forwards past the 12th (a fifth forwards row) and defencemen past the 6th (a fourth defence row) leave the first two
  // pictures and sit at the top of the third one, as "Extra Forward" and "Extra Defence", above the goalies
  let extraF = [], extraD = [];
  const scrSec = find('Scratches');
  const scrN = scrSec ? kids.slice(kids.indexOf(scrSec) + 1).reduce((n, el) => n + [...el.querySelectorAll('.p')].filter(c => [...c.querySelectorAll('svg')].some(v => !v.closest('.nm'))).length, 0) : 0;   // jerseys only, not the injury / suspension marks
  {
    const rowsOf = (t, n) => { const s0 = find(t), e0 = n ? find(n) : null; return s0 ? kids.slice(kids.indexOf(s0) + 1, e0 ? kids.indexOf(e0) : kids.length).filter(el => el.classList.contains('row')) : []; };
    const fr = rowsOf('Forwards', 'Defence').slice(4), dr = rowsOf('Defence', 'Goalies').slice(3);
    const real = rows => rows.flatMap(r => [...r.querySelectorAll('.p')].filter(c => c.querySelector('svg')));
    extraF = real(fr); extraD = real(dr);
    if (a.toLowerCase() === 'forwards') grp = grp.filter(el => !fr.includes(el));
    if (a.toLowerCase() === 'defence') grp = grp.filter(el => !dr.includes(el));
  }
  // too many scratches for the goalies picture: they move to a fourth picture (more than 3 when there are extras, more than 9 otherwise)
  const scrOwn = scrN > ((extraF.length || extraD.length) ? MAXS[0] : MAXS[1]);
  if (a.toLowerCase() === 'scratches' && !scrOwn) return null;
  if (a.toLowerCase() === 'goalies' && scrOwn) grp = grp.slice(0, grp.indexOf(scrSec));
  const old = document.getElementById('tsh-poster'); if (old) old.remove();
  let st = document.getElementById('tsh-poster-css'); if (!st) { st = document.createElement('style'); st.id = 'tsh-poster-css'; document.head.appendChild(st); }
  st.textContent = css;
  const P = document.createElement('div'); P.id = 'tsh-poster';  P.style.setProperty('--bgurl', 'url("' + bgurl + '")');
  P.innerHTML = '<div class="bg"></div><div class="bgv"></div><div class="hd"><img alt=""><div class="tn"></div><div class="sep"></div><div class="dt"></div></div><div class="bd"><div class="zoomer"></div></div>';
  P.querySelector('.hd img').src = hd.logo;
  if (hd.flag) P.querySelector('.hd img').classList.add('flag');
  if (!hd.logo) P.querySelector('.hd img').style.display = 'none';
  P.querySelector('.tn').textContent = hd.team;
  P.querySelector('.dt').textContent = hd.date;
  if (hd.mark) { const m = document.createElement('img'); m.className = 'mk ' + hd.mark; m.alt = ''; m.src = hd.marksrc || 'logo.webp'; P.querySelector('.hd').appendChild(m); }
  document.body.appendChild(P);
  const z = P.querySelector('.zoomer');
  const hasExtras = a.toLowerCase() === 'goalies' && (extraF.length || extraD.length);
  if (hasExtras) {
    const cols = document.createElement('div'); cols.className = 'cols';
    const row = document.createElement('div'); row.className = 'row';
    const n = extraF.length + extraD.length;
    // three or more extras (e.g. 8 defencemen): a grid, and each tab spans its own players (like two backup goalies in the NCAA)
    if (n >= 3) { cols.classList.add('g3'); row.classList.add('g3');
      for (const el of [cols, row]) el.style.gridTemplateColumns = 'repeat(' + n + ',minmax(0,1fr))'; }
    let col = 1;
    for (const [t, cells] of [['Extra Forward', extraF], ['Extra Defence', extraD]]) if (cells.length) {
      const ch = document.createElement('div'); ch.className = 'ch'; ch.textContent = t; cols.appendChild(ch);
      if (n >= 3) ch.style.gridColumn = col + ' / span ' + cells.length;
      for (const c of cells) { if (n >= 3) c.style.gridColumn = String(col++); row.appendChild(c); }
    }
    z.appendChild(cols); z.appendChild(row);
  }
  for (const el of grp) {
    if (el === s && !['goalies', 'scratches'].includes(a.toLowerCase())) continue;     // the LW / C / RW (LD / RD) tabs say it already; Goalies keeps no bar either, its Starter / Backup tabs do
    z.appendChild(el);
  }
  // a goalies picture with extras, and the scratches picture: everything packed at the top under the header, not spread over the page
  if (hasExtras || a.toLowerCase() === 'scratches') { z.style.justifyContent = 'flex-start'; z.style.flex = 'none'; P.querySelector('.bd').style.justifyContent = 'flex-start'; }
  // empty cells (the missing 12th or 13th forward, a 7th defenceman) keep no glow: it belongs behind a jersey only
  P.querySelectorAll('.p').forEach(c => { if (!c.querySelector('svg')) c.classList.add('ph'); });
  // a forwards row with only two players (11 forwards): each one sits halfway between the two players above it; a lone player (10 forwards) sits in the middle (C) column
  if (a.toLowerCase() === 'forwards') {
    for (const el of [...z.children]) if (el.classList.contains('row') && [1, 2].includes(el.querySelectorAll('.p:not(.ph)').length)) el.classList.add('fw2');
  }
  // goalies with no scratches: a hidden block the size of a typical scratches row keeps the goalies where they sit on a normal goalies picture
  if (a.toLowerCase() === 'goalies' && !hasExtras && !grp.some(el => el.classList && el.classList.contains('sec') && /scratch/i.test(el.textContent))) {
    const sp = document.createElement('div'); sp.style.cssText = 'height:' + SPACER + 'px;visibility:hidden;flex:none'; z.appendChild(sp);
  }
  return true;
}
"""

JS_FIT = """
() => {
  const P = document.getElementById('tsh-poster'), bd = P.querySelector('.bd'), z = P.querySelector('.zoomer');
  // logo: centre the VISIBLE part of the logo between the header's top and bottom lines (many logo files carry uneven transparent padding)
  const lg = P.querySelector('.hd img');
  try {
    const nw = lg.naturalWidth, nh = lg.naturalHeight;
    if (nw && nh) {
      const c = document.createElement('canvas'); c.width = nw; c.height = nh;
      const cx = c.getContext('2d'); cx.drawImage(lg, 0, 0);
      const px = cx.getImageData(0, 0, nw, nh).data; let top = -1, bot = -1;
      for (let y = 0; y < nh && top < 0; y++) for (let x = 0; x < nw; x++) if (px[(y * nw + x) * 4 + 3] > 40) { top = y; break; }
      for (let y = nh - 1; y >= 0 && bot < 0; y--) for (let x = 0; x < nw; x++) if (px[(y * nw + x) * 4 + 3] > 40) { bot = y; break; }
      if (top >= 0 && bot >= top) {
        lg.style.transform = 'none';
        const r = lg.getBoundingClientRect(), h = P.querySelector('.hd').getBoundingClientRect();
        const sc = Math.min(r.width / nw, r.height / nh), oy = r.top + (r.height - nh * sc) / 2;
        const visMid = oy + ((top + bot + 1) / 2) * sc, barMid = (h.top + 3 + h.bottom - 3) / 2;
        lg.style.transform = 'translateY(' + (barMid - visMid).toFixed(1) + 'px)';
      }
    }
  } catch (e) {}
  // header: a long team name shrinks until the name, the divider, the date and the Top Six badge all fit on the bar
  const hd = P.querySelector('.hd'), tn = hd.querySelector('.tn'); let fs = 46;
  const hdUsed = () => { const cs = getComputedStyle(hd); const kids = [...hd.children].filter(c => getComputedStyle(c).position !== 'absolute'); return kids.reduce((a, c) => a + c.getBoundingClientRect().width, 0) + parseFloat(cs.columnGap || 0) * Math.max(0, kids.length - 1); };
  const hdAvail = () => { const cs = getComputedStyle(hd); return hd.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight); };
  while (fs > 22 && hdUsed() > hdAvail() - 2) { fs -= 1; tn.style.fontSize = fs + 'px'; }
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


SCRATCH_SPACER = 290      # css px: about one row of three scratches with its bar
JERSEY_W = {"forwards": 148, "defence": 200, "goalies": 176, "scratches": 176}


MARK_B64 = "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"


def _mark_src():
    """The round Top Six badge (transparent webp), shown at the right end of the header."""
    return "data:image/webp;base64," + MARK_B64


SITE_MARK = "hdr"       # the small Top Six badge at the right end of the header bar ("hdr"); None = no badge


def poster_shots(shooter, key, head, col, mark=None):
    """shooter: an open shots.Shooter. head: {"team","date"}; col: the team's colour row. -> [(name, jpeg_bytes)]."""
    p = shooter.page
    main, dark, accent = team_palette(col)
    p.set_viewport_size({"width": W, "height": H})
    p.evaluate("(k)=>render(k)", key)
    p.evaluate("document.fonts.ready.then(()=>1)")
    p.wait_for_function("(()=>{const b=document.getElementById('bgimg');return !b||b.complete})()")
    p.wait_for_timeout(1500)
    logo = p.evaluate("(()=>{const i=document.getElementById('teamLogo');return i?i.src:''})()")
    bgurl = p.evaluate("(()=>{const b=document.getElementById('bgimg');return b?b.src:''})()")
    flag = False
    if not logo:      # national teams: the site's own flag picture (WJC_FLAG, all 3:2) where clubs have a logo
        logo = p.evaluate("(k)=>{try{const m=String(WJC_FLAG[k]||'').match(/src=\"([^\"]+)\"/);return m?m[1]:''}catch(e){return ''}}", key) or ""
        flag = bool(logo)
    head = dict(head, logo=logo, flag=flag, mark=mark or SITE_MARK, marksrc=_mark_src())
    out = []
    for name, a, b in GROUPS:
        # the page is re-rendered for each group because building a poster moves the rows out of the page
        p.evaluate("(k)=>render(k)", key)
        p.wait_for_timeout(900)
        stripes = team_stripes(col, accent)
        rim, g1, g2 = jersey_look(col)
        css = CSS % {"W": W, "H": H, "main": _css(main), "dark": _css(dark), "accent": _css(accent), "jw": JERSEY_W[name], "rim": rim, "g1": g1, "g2": g2,
                     "atext": _css(accent_text(stripes)), "extra": stripe_css(stripes)}
        ok = p.evaluate(JS_BUILD, [a, b, head, css, bgurl, SCRATCH_SPACER, key.startswith("wjc_"), MAX_SCRATCH_ON_GOALIES])
        if not ok: continue
        p.wait_for_timeout(500)
        try:   # the posting machine has no Anton / Roboto Condensed installed; the CSS @import fetches them, so wait for them
            p.evaluate("Promise.all([document.fonts.load('46px Anton'),document.fonts.load('700 19px \"Roboto Condensed\"')]).then(()=>1)")
        except Exception: pass
        p.evaluate(JS_FIT)
        p.wait_for_timeout(300)
        out.append((name, p.screenshot(type="jpeg", quality=90, clip={"x": 0, "y": 0, "width": W, "height": H})))
    return out
