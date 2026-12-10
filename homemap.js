/* Top Six Hockey - map homepage (preview). Loaded by index.html when html.mapprev is set. */
(function () {
  "use strict";
  var T = {
    // OHL
    barrie: [44.39, -79.69, "OHL"], brampton: [43.69, -79.76, "OHL"], hamilton: [43.14, -80.26, "OHL"], erie: [42.13, -80.09, "OHL"],
    flint: [43.01, -83.69, "OHL"], guelph: [43.55, -80.25, "OHL"], kingston: [44.23, -76.49, "OHL"], kitchener: [43.45, -80.49, "OHL"],
    london: [42.98, -81.25, "OHL"], niagara: [43.16, -79.24, "OHL"], northbay: [46.31, -79.46, "OHL"], oshawa: [43.90, -78.86, "OHL"],
    ottawa: [45.40, -75.68, "OHL"], owensound: [44.57, -80.94, "OHL"], peterborough: [44.30, -78.32, "OHL"], saginaw: [43.42, -83.95, "OHL"],
    sarnia: [42.97, -82.40, "OHL"], soo: [46.52, -84.33, "OHL"], sudbury: [46.49, -80.99, "OHL"], windsor: [42.30, -83.02, "OHL"],
    // WHL
    whl_brandon: [49.85, -99.95, "WHL"], whl_calgary: [51.04, -114.07, "WHL"], whl_edmonton: [53.55, -113.49, "WHL"], whl_everett: [47.98, -122.20, "WHL"],
    whl_kamloops: [50.67, -120.33, "WHL"], whl_kelowna: [49.89, -119.50, "WHL"], whl_lethbridge: [49.69, -112.84, "WHL"], whl_medhat: [50.04, -110.68, "WHL"],
    whl_moosejaw: [50.39, -105.53, "WHL"], whl_penticton: [49.49, -119.59, "WHL"], whl_portland: [45.53, -122.67, "WHL"], whl_pa: [53.20, -105.75, "WHL"],
    whl_pg: [53.92, -122.75, "WHL"], whl_reddeer: [52.27, -113.81, "WHL"], whl_regina: [50.45, -104.61, "WHL"], whl_saskatoon: [52.13, -106.67, "WHL"],
    whl_seattle: [47.38, -122.23, "WHL"], whl_spokane: [47.66, -117.43, "WHL"], whl_swift: [50.29, -107.80, "WHL"], whl_tricity: [46.21, -119.14, "WHL"],
    whl_vancouver: [49.10, -122.66, "WHL"], whl_victoria: [48.43, -123.37, "WHL"], whl_wenatchee: [47.42, -120.31, "WHL"],
    // QMJHL
    qmjhl_baiecomeau: [49.22, -68.15, "QMJHL"], qmjhl_blainville: [45.61, -73.84, "QMJHL"], qmjhl_capbreton: [46.14, -60.19, "QMJHL"],
    qmjhl_charlottetown: [46.24, -63.13, "QMJHL"], qmjhl_chicoutimi: [48.43, -71.07, "QMJHL"], qmjhl_drummondville: [45.88, -72.48, "QMJHL"],
    qmjhl_gatineau: [45.48, -75.70, "QMJHL"], qmjhl_halifax: [44.65, -63.58, "QMJHL"], qmjhl_moncton: [46.09, -64.78, "QMJHL"],
    qmjhl_newfoundland: [47.56, -52.71, "QMJHL"], qmjhl_quebec: [46.81, -71.21, "QMJHL"], qmjhl_rimouski: [48.45, -68.52, "QMJHL"],
    qmjhl_rouyn: [48.24, -79.02, "QMJHL"], qmjhl_saintjohn: [45.27, -66.06, "QMJHL"], qmjhl_shawinigan: [46.57, -72.75, "QMJHL"],
    qmjhl_sherbrooke: [45.40, -71.89, "QMJHL"], qmjhl_valdor: [48.10, -77.78, "QMJHL"], qmjhl_victoriaville: [46.06, -71.96, "QMJHL"],
    // USHL
    ushl_cedarrapids: [41.98, -91.67, "USHL"], ushl_chicago: [41.89, -88.31, "USHL"], ushl_desmoines: [41.63, -93.71, "USHL"],
    ushl_dubuque: [42.50, -90.66, "USHL"], ushl_fargo: [46.88, -96.79, "USHL"], ushl_greenbay: [44.52, -88.02, "USHL"],
    ushl_lincoln: [40.81, -96.70, "USHL"], ushl_madison: [43.07, -89.40, "USHL"], ushl_muskegon: [43.23, -86.25, "USHL"],
    ushl_omaha: [41.20, -96.04, "USHL"], ushl_siouxcity: [42.50, -96.40, "USHL"], ushl_siouxfalls: [43.55, -96.73, "USHL"],
    ushl_tricity: [40.70, -99.08, "USHL"], ushl_usntdp17: [42.37, -83.47, "USHL"], ushl_usntdp18: [42.37, -83.47, "USHL"],
    ushl_waterloo: [42.49, -92.34, "USHL"], ushl_youngstown: [41.10, -80.65, "USHL"],
    // NCAA - Big Ten
    ncaa_michiganstate: [42.73, -84.48, "NCAA"], ncaa_michigan: [42.28, -83.74, "NCAA"], ncaa_minnesota: [44.98, -93.23, "NCAA"],
    ncaa_notredame: [41.70, -86.24, "NCAA"], ncaa_ohiostate: [40.00, -83.02, "NCAA"], ncaa_pennstate: [40.80, -77.86, "NCAA"],
    ncaa_wisconsin: [43.07, -89.41, "NCAA"],
    // NCHC
    ncaa_arizonastate: [33.42, -111.93, "NCAA_NCHC"], ncaa_coloradocollege: [38.85, -104.82, "NCAA_NCHC"], ncaa_denver: [39.68, -104.96, "NCAA_NCHC"],
    ncaa_miamioh: [39.51, -84.73, "NCAA_NCHC"], ncaa_minnesotaduluth: [46.82, -92.08, "NCAA_NCHC"], ncaa_northdakota: [47.92, -97.03, "NCAA_NCHC"],
    ncaa_omaha: [41.26, -95.94, "NCAA_NCHC"], ncaa_stcloudstate: [45.55, -94.15, "NCAA_NCHC"], ncaa_stthomas: [44.94, -93.19, "NCAA_NCHC"],
    ncaa_westernmichigan: [42.28, -85.61, "NCAA_NCHC"],
    // Hockey East
    ncaa_bostoncollege: [42.34, -71.17, "NCAA_HE"], ncaa_bostonuniversity: [42.35, -71.10, "NCAA_HE"], ncaa_maine: [44.90, -68.67, "NCAA_HE"],
    ncaa_unh: [43.13, -70.93, "NCAA_HE"], ncaa_northeastern: [42.34, -71.09, "NCAA_HE"], ncaa_providence: [41.84, -71.44, "NCAA_HE"],
    ncaa_umass: [42.39, -72.53, "NCAA_HE"], ncaa_vermont: [44.48, -73.20, "NCAA_HE"], ncaa_merrimack: [42.67, -71.12, "NCAA_HE"],
    ncaa_uconn: [41.81, -72.25, "NCAA_HE"], ncaa_umasslowell: [42.65, -71.32, "NCAA_HE"],
    // CCHA
    ncaa_augustana: [43.52, -96.74, "NCAA_CCHA"], ncaa_bemidjistate: [47.47, -94.88, "NCAA_CCHA"], ncaa_bowlinggreen: [41.37, -83.65, "NCAA_CCHA"],
    ncaa_ferrisstate: [43.70, -85.48, "NCAA_CCHA"], ncaa_lakesuperiorstate: [46.49, -84.36, "NCAA_CCHA"], ncaa_michigantech: [47.12, -88.55, "NCAA_CCHA"],
    ncaa_minnesotastate: [44.16, -93.99, "NCAA_CCHA"], ncaa_northernmichigan: [46.56, -87.40, "NCAA_CCHA"],
    // ECAC
    ncaa_brown: [41.83, -71.40, "NCAA_ECAC"], ncaa_clarkson: [44.66, -74.98, "NCAA_ECAC"], ncaa_cornell: [42.45, -76.48, "NCAA_ECAC"],
    ncaa_dartmouth: [43.70, -72.29, "NCAA_ECAC"], ncaa_harvard: [42.37, -71.12, "NCAA_ECAC"], ncaa_princeton: [40.35, -74.66, "NCAA_ECAC"],
    ncaa_quinnipiac: [41.42, -72.90, "NCAA_ECAC"], ncaa_rpi: [42.73, -73.68, "NCAA_ECAC"], ncaa_stlawrence: [44.59, -75.16, "NCAA_ECAC"],
    ncaa_union: [42.82, -73.93, "NCAA_ECAC"], ncaa_yale: [41.31, -72.93, "NCAA_ECAC"], ncaa_colgate: [42.82, -75.54, "NCAA_ECAC"],
    // Atlantic Hockey America
    ncaa_airforce: [39.01, -104.88, "NCAA_AHA"], ncaa_army: [41.39, -73.96, "NCAA_AHA"], ncaa_bentley: [42.39, -71.22, "NCAA_AHA"],
    ncaa_canisius: [42.93, -78.85, "NCAA_AHA"], ncaa_holycross: [42.24, -71.81, "NCAA_AHA"], ncaa_niagara: [43.14, -79.04, "NCAA_AHA"],
    ncaa_robertmorris: [40.51, -80.20, "NCAA_AHA"], ncaa_sacredheart: [41.22, -73.24, "NCAA_AHA"], ncaa_rit: [43.08, -77.67, "NCAA_AHA"],
    // Independent
    ncaa_alaska: [64.84, -147.72, "NCAA_IND"], ncaa_lindenwood: [38.79, -90.50, "NCAA_IND"], ncaa_liu: [40.69, -73.98, "NCAA_IND"],
    ncaa_alaskaanchorage: [61.19, -149.82, "NCAA_IND"], ncaa_maryville: [38.64, -90.53, "NCAA_IND"], ncaa_stonehill: [42.06, -71.10, "NCAA_IND"]
  };
  var NCAA_STATES = ["MN", "MI", "IN", "OH", "PA", "NY", "NJ", "CT", "RI", "MA", "VT", "NH", "ME", "CO", "AZ", "AK", "MO", "WI", "ND", "NE", "SD"];
  var L = [
    { id: "OHL", name: "OHL", full: "Ontario Hockey League", col: "#e8424a", at: [48.3, -84.5], own: ["ON"], foot: ["ON", "MI", "PA"] },
    { id: "WHL", name: "WHL", full: "Western Hockey League", col: "#f4b223", at: [55.2, -117], own: ["BC", "AB", "SK", "MB", "WA", "OR"], foot: ["BC", "AB", "SK", "MB", "WA", "OR"] },
    { id: "QMJHL", name: "QMJHL", full: "Quebec Maritimes Junior Hockey League", col: "#3d8bfd", at: [50.6, -70.5], own: ["QC", "NB", "NS", "PE", "NL"], foot: ["QC", "NB", "NS", "PE", "NL"] },
    { id: "USHL", name: "USHL", full: "United States Hockey League", col: "#2fbf71", at: [42.6, -97.4], own: ["IA", "IL", "NE", "ND", "SD", "WI"], foot: ["IA", "IL", "NE", "ND", "SD", "WI", "MI", "OH"] },
    { id: "NCAA", name: "NCAA", full: "NCAA Division I", col: "#a77bff", at: [40.6, -79.6], own: ["MN", "MI", "IN", "OH", "PA", "NY", "NJ", "CT", "RI", "MA", "VT", "NH", "ME", "CO", "AZ", "AK", "MO"], foot: NCAA_STATES }
  ];
  var CONF = [
    { id: "NCAA", name: "Big Ten", col: "#4f8cff", at: [41.2, -86.4], foot: ["MI", "MN", "IN", "OH", "PA", "WI"] },
    { id: "NCAA_NCHC", name: "NCHC", col: "#f4b223", at: [42.3, -101.5], foot: ["AZ", "CO", "OH", "MN", "ND", "NE", "MI"] },
    { id: "NCAA_CCHA", name: "CCHA", col: "#2fbf71", at: [47.6, -90.2], foot: ["SD", "MN", "OH", "MI"] },
    { id: "NCAA_ECAC", name: "ECAC", col: "#e8424a", at: [43.6, -76.2], foot: ["RI", "NY", "NH", "MA", "NJ", "CT"] },
    { id: "NCAA_HE", name: "Hockey East", col: "#36c5d9", at: [45.6, -69.6], foot: ["MA", "ME", "NH", "RI", "VT", "CT"] },
    { id: "NCAA_AHA", name: "Atlantic Hockey", col: "#ff8a3d", at: [39.9, -78.2], foot: ["CO", "NY", "MA", "PA", "CT"] },
    { id: "NCAA_IND", name: "Independent", col: "#d6d9de", at: [37.6, -92.6], foot: ["AK", "MO", "NY", "MA"] }
  ];
  function lgOf(k) { var g = T[k][2]; return /^NCAA/.test(g) ? "NCAA" : g; }
  function dis(k) { return typeof ECAC_DIS !== "undefined" && !!ECAC_DIS[k]; }
  function nm(k) { return (typeof C !== "undefined" && C[k] && C[k][0]) || k; }

  var M, P, root, svg, vbG, landG, ov, lines, crumb, chips, cur, W = 0, H = 0, state = { lv: 0, lg: null, cf: null }, anim = 0, hov = null;
  var RAD = Math.PI / 180;
  function proj(lat, lon) {
    var r = P.F / Math.pow(Math.tan(Math.PI / 4 + lat * RAD / 2), P.n), t = P.n * (lon - P.l0) * RAD;
    return [(r * Math.sin(t) + P.ox) * P.S, (-(P.r0 - r * Math.cos(t)) + P.oy) * P.S];
  }
  function el(tag, attrs, html) { var e = document.createElement(tag); if (attrs) for (var a in attrs) e.setAttribute(a, attrs[a]); if (html != null) e.innerHTML = html; return e; }
  function sel(tag, attrs) { var e = document.createElementNS("http://www.w3.org/2000/svg", tag); if (attrs) for (var a in attrs) e.setAttribute(a, attrs[a]); return e; }

  var CSS =
    "html.maphome main,html.maphome #contactUs{display:none!important}" +
    "#tsMap{position:relative;max-width:1200px;margin:14px auto 22px;padding:0 12px;color:#e9f1f8;font-family:inherit}" +
    "#tsMap .mbox{position:relative;border-radius:18px;overflow:hidden;border:1px solid #22364b;background:#061226;height:min(72vh,720px);min-height:420px;box-shadow:0 10px 40px rgba(0,0,0,.45)}" +
    "#tsMap svg.map{position:absolute;inset:0;width:100%;height:100%;display:block}#tsMap .mbox::after{content:'';position:absolute;inset:0;pointer-events:none;z-index:1;background:radial-gradient(ellipse 110% 55% at 50% -18%,rgba(90,175,255,.34),rgba(40,110,200,.12) 45%,transparent 70%);box-shadow:inset 0 0 90px rgba(0,0,0,.6)}#tsMap .ov,#tsMap svg.lines{z-index:2}" +
    "#tsMap .grid{position:absolute;inset:0;pointer-events:none;background-image:linear-gradient(rgba(120,170,220,.03) 1px,transparent 1px),linear-gradient(90deg,rgba(120,170,220,.03) 1px,transparent 1px);background-size:48px 48px;mix-blend-mode:screen}" +
    "#tsMap .r{fill:rgba(0,0,0,0);stroke:rgba(140,195,240,.16);stroke-width:1;vector-effect:non-scaling-stroke;transition:fill .25s,opacity .25s}" +
    "#tsMap .r.mine{cursor:pointer}" +
    "#tsMap .r.on{fill:var(--hc);fill-opacity:.3;stroke:var(--hc);stroke-opacity:.9;stroke-width:1.6}" +
    "#tsMap .r.soft{fill:rgba(140,190,255,.06);stroke:rgba(160,210,255,.35)}#tsMap .r.dim{fill:rgba(2,8,18,.5)}" +
    "#tsMap .ctx{fill:none}" +
    "#tsMap .ov{position:absolute;inset:0;pointer-events:none}" +
    "#tsMap .lab{position:absolute;transform:translate(-50%,-50%);pointer-events:auto;cursor:pointer;background:none;border:0;padding:6px 10px;color:#fff;text-align:center;font:inherit;transition:opacity .3s,transform .2s}" +
    "#tsMap .lab .ring{display:block;width:16px;height:16px;margin:0 auto 4px;border-radius:50%;border:2px solid rgba(255,255,255,.85);box-shadow:0 0 0 4px rgba(255,255,255,.12),0 0 14px var(--hc);background:radial-gradient(circle,var(--hc) 0 35%,transparent 40%)}" +
    "#tsMap .lab b{display:block;white-space:nowrap;font-weight:800;font-style:italic;letter-spacing:.06em;font-size:clamp(15px,2vw,24px);text-shadow:0 2px 6px rgba(0,0,0,.8);text-transform:uppercase}" +
    "#tsMap .lab small{display:block;font-size:11px;opacity:0;letter-spacing:.04em;color:#cfe0ee;text-shadow:0 1px 4px #000;transition:opacity .2s;white-space:nowrap}" +
    "#tsMap .lab.hot{transform:translate(-50%,-50%) scale(1.08)}#tsMap .lab.hot small{opacity:1}#tsMap .lab.hot .ring{border-color:#fff;box-shadow:0 0 0 6px rgba(255,255,255,.18),0 0 22px var(--hc)}" +
    "#tsMap .lab.c b{font-size:clamp(13px,1.6vw,19px)}" +
    "#tsMap .dot{position:absolute;width:5px;height:5px;margin:-2.5px 0 0 -2.5px;border-radius:50%;background:var(--hc);box-shadow:0 0 6px var(--hc);opacity:.75;transition:opacity .3s}" +
    "#tsMap .tm{position:absolute;width:var(--s);height:var(--s);margin:calc(var(--s)/-2) 0 0 calc(var(--s)/-2);padding:0;border:0;background:none;pointer-events:auto;cursor:pointer;opacity:0;transform:scale(.6);transition:opacity .35s,transform .25s;filter:drop-shadow(0 2px 5px rgba(0,0,0,.7))}" +
    "#tsMap .tm.in{opacity:1;transform:scale(1)}#tsMap .tm.in:hover,#tsMap .tm.in:focus-visible{transform:scale(1.25);z-index:5;outline:none}" +
    "#tsMap .tm img{width:100%;height:100%;object-fit:contain;display:block}" +
    "#tsMap .tm .ini{display:flex;width:100%;height:100%;border-radius:50%;align-items:center;justify-content:center;font-weight:800;font-size:12px;border:2px solid #fff}" +
    "#tsMap .tm.off{cursor:default;filter:grayscale(1) brightness(.75) drop-shadow(0 2px 5px rgba(0,0,0,.7))}#tsMap .tm.off.in{opacity:.55}#tsMap .tm.off:hover{transform:scale(1)}" +
    "#tsMap .tip{position:absolute;pointer-events:none;background:rgba(6,14,24,.92);border:1px solid #2c4760;border-radius:8px;padding:5px 9px;font-size:13px;font-weight:600;white-space:nowrap;transform:translate(-50%,calc(-100% - 10px));opacity:0;transition:opacity .15s;z-index:9}" +
    "#tsMap .tip.on{opacity:1}" +
    "#tsMap svg.lines{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}" +
    "#tsMap .top{position:absolute;left:16px;top:14px;right:16px;display:flex;align-items:center;gap:10px;z-index:6;pointer-events:none}" +
    "#tsMap .back{pointer-events:auto;display:none;border:1px solid #3a5875;background:rgba(10,22,36,.85);color:#fff;border-radius:999px;padding:6px 12px;font:inherit;font-size:14px;font-weight:600;cursor:pointer}" +
    "#tsMap .back:hover{background:#18324c}" +
    "#tsMap .crumb{font-weight:800;font-style:italic;letter-spacing:.05em;text-transform:uppercase;font-size:clamp(15px,2.2vw,26px);text-shadow:0 2px 8px #000}" +
    "#tsMap .crumb span{display:block;font-size:12px;font-style:normal;font-weight:600;letter-spacing:.03em;text-transform:none;color:#a9c0d4}" +
    "#tsMap .chips{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:12px 0 0}" +
    "#tsMap .chips button{border:1px solid #2f4a64;background:#0f1d2c;color:#e9f1f8;border-radius:999px;padding:8px 14px;font:inherit;font-weight:700;font-size:14px;cursor:pointer;display:inline-flex;align-items:center;gap:7px}" +
    "#tsMap .chips button i{width:9px;height:9px;border-radius:50%;background:var(--hc);box-shadow:0 0 8px var(--hc)}" +
    "#tsMap .chips button:hover,#tsMap .chips button.hot{border-color:var(--hc);background:#15283c}" +
    "#tsMap .skip{display:block;text-align:center;margin:12px auto 0;color:#9fb6ca;font-size:14px;background:none;border:0;cursor:pointer;font:inherit;text-decoration:underline}" +
    "#tsMap .credit{position:absolute;right:10px;bottom:6px;font-size:10px;color:#5d7891;pointer-events:none}" +
    "@media (max-width:700px){#tsMap{padding:0 8px}#tsMap .mbox{height:68vh;min-height:380px}#tsMap .lab small{display:none}}";

  function addCss() { if (!document.getElementById("tsMapCss")) { var s = el("style", { id: "tsMapCss" }); s.textContent = CSS; document.head.appendChild(s); } }

  function build() {
    addCss();
    root = el("section", { id: "tsMap", "aria-label": "Choose a league on the map" });
    var box = el("div", { class: "mbox" });
    svg = sel("svg", { class: "map", preserveAspectRatio: "none" });
    var ctx = sel("path", { class: "ctx", d: M.ctx });
    landG = sel("g");
    for (var k in M.regions) {
      var p = sel("path", { class: "r", d: M.regions[k], "data-r": k });
      landG.appendChild(p);
    }
    var nimg = sel("image", { href: "/homemap-night.webp?v=2", x: -500, y: -300, width: M.proj.W + 1000, height: M.proj.H + 700, preserveAspectRatio: "none" }); svg.appendChild(nimg); svg.appendChild(landG);
    lines = sel("svg", { class: "lines" });
    ov = el("div", { class: "ov" });
    var tip = el("div", { class: "tip" }); ov.appendChild(tip);
    var top = el("div", { class: "top" });
    var back = el("button", { class: "back", type: "button" }, "&larr; Back");
    crumb = el("div", { class: "crumb" });
    top.appendChild(back); top.appendChild(crumb);
    box.appendChild(svg); box.appendChild(el("div", { class: "grid" })); box.appendChild(lines); box.appendChild(ov); box.appendChild(top);
    box.appendChild(el("div", { class: "credit" }, "Map: Natural Earth"));
    root.appendChild(box);
    chips = el("div", { class: "chips" });
    root.appendChild(chips);
    var skip = el("button", { class: "skip", type: "button" }, "Skip the map and go to lineups");
    root.appendChild(skip);
    var hdr = document.querySelector("header");
    hdr.parentNode.insertBefore(root, hdr.nextSibling);

    back.addEventListener("click", goBack);
    skip.addEventListener("click", function () { hide(true); });
    landG.addEventListener("click", function (e) {
      var r = e.target.getAttribute && e.target.getAttribute("data-r"); if (!r || state.lv !== 0) return;
      var l = ownerOf(r); if (l) pick(l);
    });
    landG.addEventListener("mouseover", function (e) {
      var r = e.target.getAttribute && e.target.getAttribute("data-r"); if (!r || state.lv !== 0) return;
      highlight(ownerOf(r));
    });
    landG.addEventListener("mouseleave", function () { if (state.lv === 0) highlight(null); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && root.style.display !== "none" && state.lv > 0) goBack(); });
    window.addEventListener("resize", function () { measure(); setView(target(), 0); });
    root._tip = tip;
  }

  function ownerOf(r) { for (var i = 0; i < L.length; i++) if (L[i].own.indexOf(r) >= 0) return L[i]; return null; }

  function measure() { var b = svg.getBoundingClientRect(); W = b.width; H = b.height; }
  function fit(pts, pad, minW) {
    var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    pts.forEach(function (p) { x0 = Math.min(x0, p[0]); y0 = Math.min(y0, p[1]); x1 = Math.max(x1, p[0]); y1 = Math.max(y1, p[1]); });
    var w = Math.max(x1 - x0, minW || 0), h = Math.max(y1 - y0, (minW || 0) * 0.5), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    w *= 1 + pad * 2; h *= 1 + pad * 2;
    var a = W / H; if (w / h < a) w = h * a; else h = w / a;
    return [cx - w / 2, cy - h / 2, w, h];
  }
  function teamsOf(id, isConf) { return Object.keys(T).filter(function (k) { return isConf ? T[k][2] === id : lgOf(k) === id; }); }
  function target() {
    if (state.lv === 0) {
      var pts = [[64, -168], [70, -100], [58, -56], [25.5, -80], [31, -118]].map(function (a) { return proj(a[0], a[1]); });
      return fit(pts, 0.0);
    }
    var ks = state.cf ? teamsOf(state.cf.id, true) : teamsOf(state.lg.id);
    if (state.lv === 1 && state.lg.id === "NCAA") ks = ks.filter(function (k) { return T[k][0] < 55; });
    var pts2 = ks.map(function (k) { return proj(T[k][0], T[k][1]); });
    if (state.lv === 1 && state.lg.id === "NCAA") CONF.forEach(function (c) { pts2.push(proj(c.at[0], c.at[1])); });
    return fit(pts2, state.cf && state.cf.id === "NCAA_IND" ? 0.08 : 0.16, 160);
  }
  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function setView(to, ms, done) {
    cancelAnimationFrame(anim);
    if (!cur || !ms) { cur = to; apply(); if (done) done(); return; }
    var from = cur.slice(), t0 = performance.now();
    (function step(now) {
      var t = Math.min(1, (now - t0) / ms), e = ease(t);
      cur = from.map(function (v, i) { return v + (to[i] - v) * e; });
      apply();
      if (t < 1) anim = requestAnimationFrame(step); else if (done) done();
    })(t0);
  }
  function apply() {
    svg.setAttribute("viewBox", cur.join(" "));
    var items = ov.querySelectorAll("[data-x]");
    for (var i = 0; i < items.length; i++) {
      var it = items[i], s = scr(+it.getAttribute("data-x"), +it.getAttribute("data-y"));
      it.style.left = (s[0] + (+it.getAttribute("data-dx") || 0)) + "px"; it.style.top = (s[1] + (+it.getAttribute("data-dy") || 0)) + "px";
    }
  }
  function scr(x, y) { return [(x - cur[0]) / cur[2] * W, (y - cur[1]) / cur[3] * H]; }

  function highlight(l, cls) {
    hov = l;
    var on = l ? l.foot : [];
    var ps = landG.children;
    for (var i = 0; i < ps.length; i++) {
      var r = ps[i].getAttribute("data-r"), hit = on.indexOf(r) >= 0;
      ps[i].classList.toggle("on", hit);
      ps[i].style.setProperty("--hc", l ? l.col : "");
      ps[i].classList.toggle("mine", state.lv === 0 && !!ownerOf(r));
    }
    var labs = ov.querySelectorAll(".lab, .chips button");
    [].forEach.call(ov.querySelectorAll(".lab"), function (b) { b.classList.toggle("hot", !!l && b.getAttribute("data-id") === l.id); });
    [].forEach.call(chips.querySelectorAll("button"), function (b) { b.classList.toggle("hot", !!l && b.getAttribute("data-id") === l.id); });
  }
  function soft(list) {
    var ps = landG.children;
    for (var i = 0; i < ps.length; i++) { ps[i].classList.remove("on"); var inl = list.indexOf(ps[i].getAttribute("data-r")) >= 0; ps[i].classList.toggle("soft", inl); ps[i].classList.toggle("dim", list.length > 0 && !inl); }
  }

  function clearOv() { [].slice.call(ov.children).forEach(function (c) { if (c !== root._tip) c.remove(); }); lines.innerHTML = ""; root._tip.classList.remove("on"); }

  function addLabel(obj, conf) {
    var p = proj(obj.at[0], obj.at[1]);
    var b = el("button", { type: "button", class: "lab" + (conf ? " c" : ""), "data-id": obj.id, "data-x": p[0], "data-y": p[1] },
      '<span class="ring"></span><b>' + obj.name + "</b><small>" + (obj.full || (teamsOf(obj.id, true).length + " teams")) + "</small>");
    b.style.setProperty("--hc", obj.col);
    b.addEventListener("mouseenter", function () { highlight(obj); });
    b.addEventListener("mouseleave", function () { highlight(null); if (state.lv === 1) soft(state.lg.foot); });
    b.addEventListener("focus", function () { highlight(obj); });
    b.addEventListener("click", function () { conf ? pickConf(obj) : pick(obj); });
    ov.appendChild(b);
  }
  function addDots(list) {
    list.forEach(function (k) {
      var p = proj(T[k][0], T[k][1]), l = L.filter(function (x) { return x.id === lgOf(k); })[0];
      var d = el("i", { class: "dot", "data-x": p[0], "data-y": p[1] }); d.style.setProperty("--hc", l.col); ov.appendChild(d);
    });
  }
  function setChips(list, conf) {
    chips.innerHTML = "";
    list.forEach(function (o) {
      var b = el("button", { type: "button", "data-id": o.id }, "<i></i>" + o.name); b.style.setProperty("--hc", o.col);
      b.addEventListener("mouseenter", function () { highlight(o); });
      b.addEventListener("mouseleave", function () { highlight(null); if (state.lv === 1) soft(state.lg.foot); });
      b.addEventListener("click", function () { conf ? pickConf(o) : pick(o); });
      chips.appendChild(b);
    });
  }
  function setCrumb(t, sub) { crumb.innerHTML = t + (sub ? "<span>" + sub + "</span>" : ""); root.querySelector(".back").style.display = state.lv > 0 ? "inline-block" : "none"; }

  function showTop(ms) {
    state = { lv: 0, lg: null, cf: null };
    clearOv(); soft([]); highlight(null);
    setCrumb("Choose a league", window.matchMedia && matchMedia("(hover:hover)").matches ? "Hover over a region, then click to zoom in" : "Tap a league to zoom in");
    setChips(L, false);
    setView(target(), ms, function () {
      addDots(Object.keys(T));
      L.forEach(function (l) { addLabel(l, false); });
      apply();
    });
  }
  function pick(l) {
    state = { lv: 1, lg: l, cf: null };
    clearOv(); highlight(null); soft(l.foot);
    setCrumb(l.name, l.full);
    if (l.id === "NCAA") {
      setChips(CONF, true);
      setView(target(), 800, function () { addDots(teamsOf("NCAA")); CONF.forEach(function (c) { addLabel(c, true); }); apply(); });
      setCrumb("NCAA", "Choose a conference");
    } else {
      chips.innerHTML = "";
      setView(target(), 800, function () { addTeams(teamsOf(l.id)); });
    }
  }
  function pickConf(c) {
    state = { lv: 2, lg: L[4], cf: c };
    clearOv(); highlight(null); soft(c.foot);
    setCrumb(c.name, "NCAA Division I");
    chips.innerHTML = "";
    setView(target(), 800, function () { addTeams(teamsOf(c.id, true)); });
  }
  function goBack() { if (state.lv === 2) pick(L[4]); else showTop(800); }

  function logoSrc(k) { return (window.tsLG && window.tsLG[k]) || null; }
  function addTeams(ks) {
    var S = W < 600 ? 34 : (W < 900 ? 42 : 54);
    var nodes = ks.map(function (k) { var p = proj(T[k][0], T[k][1]), s = scr(p[0], p[1]); return { k: k, x: p[0], y: p[1], sx: s[0], sy: s[1], px: s[0], py: s[1] }; });
    // spread overlapping logos
    var min = S * 1.08;
    for (var it = 0; it < 220; it++) {
      for (var i = 0; i < nodes.length; i++) for (var j = i + 1; j < nodes.length; j++) {
        var a = nodes[i], b = nodes[j], dx = b.px - a.px, dy = b.py - a.py, d = Math.hypot(dx, dy);
        if (d < min) { if (d < 0.01) { dx = Math.cos(i + j); dy = Math.sin(i + j); d = 1; } var m = (min - d) / 2 / d; a.px -= dx * m; a.py -= dy * m; b.px += dx * m; b.py += dy * m; }
      }
      nodes.forEach(function (n) { n.px += (n.sx - n.px) * 0.02; n.py += (n.sy - n.py) * 0.02;
        n.px = Math.max(S / 2 + 4, Math.min(W - S / 2 - 4, n.px)); n.py = Math.max(S / 2 + 56, Math.min(H - S / 2 - 4, n.py)); });
    }
    var tip = root._tip;
    nodes.forEach(function (n, i) {
      var off = dis(n.k), dx = n.px - n.sx, dy = n.py - n.sy;
      if (Math.hypot(dx, dy) > 8) {
        var ln = sel("line", { x1: n.sx, y1: n.sy, x2: n.px, y2: n.py, stroke: "rgba(200,225,245,.45)", "stroke-width": 1.2 });
        var c = sel("circle", { cx: n.sx, cy: n.sy, r: 2.6, fill: "#fff" });
        lines.appendChild(ln); lines.appendChild(c);
      }
      var src = logoSrc(n.k), col = (typeof C !== "undefined" && C[n.k]) ? C[n.k] : ["", "#334", "#334", "#fff"];
      var b = el("button", { type: "button", class: "tm" + (off ? " off" : ""), "data-x": n.x, "data-y": n.y, "data-dx": dx, "data-dy": dy, "aria-label": nm(n.k) + (off ? " (coming soon)" : "") },
        src ? '<img alt="" src="' + src + '">' : '<span class="ini" style="background:' + col[1] + ";color:" + col[3] + '">' + nm(n.k).replace(/[^A-Z]/g, "").slice(0, 3) + "</span>");
      b.style.setProperty("--s", S + "px");
      b.addEventListener("mouseenter", function () { tip.textContent = nm(n.k) + (off ? " · coming soon" : ""); tip.style.left = b.style.left; tip.style.top = (parseFloat(b.style.top) - S / 2) + "px"; tip.classList.add("on"); });
      b.addEventListener("mouseleave", function () { tip.classList.remove("on"); });
      if (!off) b.addEventListener("click", function () { openTeam(n.k); });
      ov.appendChild(b);
      setTimeout(function () { b.classList.add("in"); }, 20 + i * 18);
    });
    apply();
  }

  function fire(e) { e.dispatchEvent(new Event("change", { bubbles: true })); }
  function openTeam(k) {
    var g = T[k][2], cat = document.getElementById("cat"), lg = document.getElementById("league"), tm = document.getElementById("team");
    try {
      if (cat) { cat.value = typeof catOf === "function" ? catOf(g) : g; fire(cat); }
      if (lg) { lg.value = g; fire(lg); }
      if (tm) { tm.value = k; fire(tm); }
    } catch (e) {}
    try { history.pushState({ tsMap: 0 }, "", "/?team=" + k); } catch (e) {}
    hide(false);
  }
  function hide(skip) {
    document.documentElement.classList.remove("maphome");
    root.style.display = "none";
    window.scrollTo(0, 0);
    if (skip) { try { history.pushState({ tsMap: 0 }, "", "/?lineups"); } catch (e) {} }
  }
  function show() {
    document.documentElement.classList.add("maphome");
    root.style.display = "";
    measure(); showTop(0);
  }
  function addMapBtn() {
    var bar = document.querySelector("main .bar"); if (!bar || document.getElementById("mapBtn")) return;
    var b = el("button", { type: "button", id: "mapBtn", class: "shareBtn" }, "&#127757; Map");
    b.style.cssText = "margin-left:8px";
    var sh = bar.querySelector("button");
    if (sh) { b.className = sh.className; b.style.cssText = "margin-left:8px"; }
    bar.appendChild(b);
    b.addEventListener("click", function () { try { history.pushState({ tsMap: 1 }, "", "/"); } catch (e) {} show(); window.scrollTo(0, 0); });
  }

  function init() {
    fetch("/homemap.json?v=1").then(function (r) { return r.json(); }).then(function (m) {
      M = m; P = m.proj;
      build(); addMapBtn();
      var q = location.search;
      var home = location.pathname === "/" && !/[?&]team=/.test(q) && !/lineups/.test(q);
      if (home) show(); else root.style.display = "none";
      window.addEventListener("popstate", function () {
        var h = location.pathname === "/" && !/[?&]team=/.test(location.search) && !/lineups/.test(location.search);
        if (h) show(); else if (root.style.display !== "none") hide(false);
        var m2 = location.search.match(/[?&]team=([^&]+)/), tm = document.getElementById("team");
        if (m2 && tm && tm.value !== m2[1] && T[m2[1]]) { var g = T[m2[1]][2], cat = document.getElementById("cat"), lg = document.getElementById("league");
          try { cat.value = catOf(g); fire(cat); lg.value = g; fire(lg); tm.value = m2[1]; fire(tm); } catch (e) {} }
      });
    }).catch(function () { document.documentElement.classList.remove("maphome"); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
