/* Top Six Hockey - map homepage (preview v2: switchable looks). */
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
    // PWHL (shown only while the PWHL is on: window.PWHL_ON from index.html)
    pwhl_boston: [42.35, -71.10, "PWHL"], pwhl_detroit: [42.33, -83.05, "PWHL"], pwhl_hamilton: [43.26, -79.87, "PWHL"],
    pwhl_minnesota: [44.95, -93.10, "PWHL"], pwhl_montreal: [45.50, -73.57, "PWHL"], pwhl_newyork: [40.73, -74.17, "PWHL"],
    pwhl_ottawa: [45.42, -75.69, "PWHL"], pwhl_sanjose: [37.33, -121.90, "PWHL"], pwhl_seattle: [47.62, -122.35, "PWHL"],
    pwhl_toronto: [43.64, -79.38, "PWHL"], pwhl_vancouver: [49.28, -123.11, "PWHL"], pwhl_vegas: [36.10, -115.18, "PWHL"],
    // 2027 World Juniors: Group A plays in Red Deer (Marchant Crane Centrium), Group B in Edmonton (Rogers Place)
    wjc_finland: [52.27, -113.81, "WJC"], wjc_germany: [52.27, -113.81, "WJC"], wjc_slovakia: [52.27, -113.81, "WJC"], wjc_sweden: [52.27, -113.81, "WJC"], wjc_usa: [52.27, -113.81, "WJC"],
    wjc_canada: [53.55, -113.50, "WJC"], wjc_czechia: [53.55, -113.50, "WJC"], wjc_latvia: [53.55, -113.50, "WJC"], wjc_norway: [53.55, -113.50, "WJC"], wjc_switzerland: [53.55, -113.50, "WJC"],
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
    { id: "OHL", name: "OHL", full: "Ontario Hockey League", col: "#3d8bfd", at: [48.3, -84.5], own: ["ON"], foot: ["ON", "MI", "PA"] },
    { id: "WHL", name: "WHL", full: "Western Hockey League", col: "#e8424a", at: [55.2, -117], own: ["BC", "AB", "SK", "MB", "WA", "OR"], foot: ["BC", "AB", "SK", "MB", "WA", "OR"] },
    { id: "QMJHL", name: "QMJHL", full: "Quebec Maritimes Junior Hockey League", col: "#2fbf71", at: [50.6, -70.5], own: ["QC", "NB", "NS", "PE", "NL"], foot: ["QC", "NB", "NS", "PE", "NL"] },
    { id: "USHL", name: "USHL", full: "United States Hockey League", col: "#f4b223", at: [42.6, -97.4], own: ["IA", "IL", "NE", "ND", "SD", "WI"], foot: ["IA", "IL", "NE", "ND", "SD", "WI", "MI", "OH"] },
    { id: "NCAA", name: "NCAA", full: "NCAA Division I", col: "#a77bff", at: [40.6, -79.6], own: ["MN", "MI", "IN", "OH", "PA", "NY", "NJ", "CT", "RI", "MA", "VT", "NH", "ME", "CO", "AZ", "AK", "MO"], foot: NCAA_STATES },
    { id: "PWHL", name: "PWHL", full: "Professional Women's Hockey League", col: "#ff6fae", at: [45.6, -62.8], own: ["CA", "NV"], foot: ["CA", "NV", "WA", "BC", "MN", "MI", "ON", "QC", "NY", "NJ", "MA"] },
    { id: "WJC", name: "World Juniors", full: "2027 World Junior Championship · Edmonton & Red Deer", col: "#ffcf6b", at: [64.6, -100.5], own: [], foot: ["AB"] }
  ];
  var CONF = [
    { id: "NCAA", name: "Big Ten", col: "#4f8cff", at: [41.2, -86.4], foot: ["MI", "MN", "IN", "OH", "PA", "WI"] },
    { id: "NCAA_NCHC", name: "NCHC", col: "#f4b223", at: [42.3, -101.5], foot: ["AZ", "CO", "OH", "MN", "ND", "NE", "MI"] },
    { id: "NCAA_CCHA", name: "CCHA", col: "#2fbf71", at: [47.6, -90.2], foot: ["SD", "MN", "OH", "MI"] },
    { id: "NCAA_ECAC", name: "ECAC", col: "#e8424a", at: [43.6, -76.2], foot: ["RI", "NY", "NH", "MA", "NJ", "CT"] },
    { id: "NCAA_HE", name: "Hockey East", col: "#36c5d9", at: [45.6, -69.6], foot: ["MA", "ME", "NH", "RI", "VT", "CT"] },
    { id: "NCAA_AHA", name: "AHA", col: "#ff8a3d", at: [39.9, -78.2], foot: ["CO", "NY", "MA", "PA", "CT"] },
    { id: "NCAA_IND", name: "Independent", col: "#d6d9de", at: [37.6, -92.6], foot: ["AK", "MO", "NY", "MA"] }
  ];
  function lgOf(k) { var g = T[k][2]; return /^NCAA/.test(g) ? "NCAA" : g; }
  function dis(k) { return typeof ECAC_DIS !== "undefined" && !!ECAC_DIS[k]; }
  function nm(k) { return (typeof C !== "undefined" && C[k] && C[k][0]) || k; }
  function logoKey(o) { return o.name === "Big Ten" ? "NCAA_B" : o.id; }

  var LOOKS = {
    orbit: { name: "Orbit", tilt: [24, 14], curve: [92, 100, 107], stars: 1, panel: "side", badge: "round" },
    broadcast: { name: "Broadcast", tilt: [0, 0], curve: null, stars: 0, panel: "card", badge: "tile", sweep: 1, grid: 1 },
    cinema: { name: "Cinematic", tilt: [30, 18], curve: [140, 100, 108], topPts: [[60, -150], [62, -78], [50, -56], [26, -80], [31, -121]], stars: 1, panel: "bar", badge: "glass", drift: 1, letterbox: 1 },
    classic: { name: "Classic", tilt: [0, 0], curve: null, stars: 0, panel: null, badge: null, grid: 1 }
  };
  var LOOK = "orbit", LK = LOOKS.orbit;
  try { var lq = (location.search.match(/[?&]look=(\w+)/) || [])[1]; if (LOOKS[lq]) { LOOK = lq; LK = LOOKS[lq]; } } catch (e) {}

  var M, P, LOGO = {}, root, box, planet, stage, svg, landG, lines, ov, tip, crumb, chips, panel, looksEl, backBtn;
  var cur, W = 0, H = 0, SX = 0, SY = 0, BW = 0, BH = 0, PERS = 1100, ORX = 0, ORY = 0;
  var hovL = null, state = { lv: 0, lg: null, cf: null }, anim = 0, drift = 0, base = null, arcFor = null, TON = [];
  var RAD = Math.PI / 180;
  /* Day / night map: NASA Blue Marble daytime imagery while the sun is up where the visitor is, the night lights after
     sunset. Where they are is estimated from their time zone (no location prompt). ?mapview=day / ?mapview=night forces one. */
  var TZLL = { "America/St_Johns": [47.56, -52.71], "America/Halifax": [44.65, -63.57], "America/Moncton": [46.09, -64.78], "America/Glace_Bay": [46.2, -59.96],
    "America/Toronto": [43.65, -79.38], "America/Montreal": [45.5, -73.57], "America/Nipigon": [49.01, -88.27], "America/Thunder_Bay": [48.38, -89.25],
    "America/Winnipeg": [49.9, -97.14], "America/Regina": [50.45, -104.61], "America/Swift_Current": [50.29, -107.8], "America/Edmonton": [53.55, -113.49],
    "America/Vancouver": [49.28, -123.12], "America/Whitehorse": [60.72, -135.06], "America/Yellowknife": [62.45, -114.37],
    "America/New_York": [40.71, -74.01], "America/Detroit": [42.33, -83.05], "America/Indiana/Indianapolis": [39.77, -86.16], "America/Kentucky/Louisville": [38.25, -85.76],
    "America/Chicago": [41.88, -87.63], "America/Menominee": [45.11, -87.61], "America/North_Dakota/Center": [47.12, -101.3], "America/Denver": [39.74, -104.99],
    "America/Boise": [43.62, -116.2], "America/Phoenix": [33.45, -112.07], "America/Los_Angeles": [34.05, -118.24], "America/Anchorage": [61.22, -149.9],
    "America/Juneau": [58.3, -134.42], "Pacific/Honolulu": [21.31, -157.86], "Europe/London": [51.51, -0.13], "Europe/Paris": [48.86, 2.35],
    "Europe/Berlin": [52.52, 13.4], "Europe/Stockholm": [59.33, 18.07], "Europe/Helsinki": [60.17, 24.94], "Europe/Prague": [50.08, 14.44] };
  function sunUp(when) {
    var lat = 45, lon = -(new Date(when).getTimezoneOffset()) / 4;   /* fallback: the time zone's offset gives a rough longitude */
    try { var z = Intl.DateTimeFormat().resolvedOptions().timeZone; if (TZLL[z]) { lat = TZLL[z][0]; lon = TZLL[z][1]; } } catch (e) {}
    var R = Math.PI / 180, n = when / 864e5 + 2440587.5 - 2451545.0;
    var L = (280.46 + 0.9856474 * n) % 360, g = ((357.528 + 0.9856003 * n) % 360) * R;
    var lam = (L + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * R, eps = (23.439 - 0.0000004 * n) * R;
    var dec = Math.asin(Math.sin(eps) * Math.sin(lam)), ra = Math.atan2(Math.cos(eps) * Math.sin(lam), Math.cos(lam));
    var gmst = (18.697374558 + 24.06570982441908 * n) % 24, ha = (gmst * 15 + lon) * R - ra;
    var el = Math.asin(Math.sin(lat * R) * Math.sin(dec) + Math.cos(lat * R) * Math.cos(dec) * Math.cos(ha)) / R;
    return el > -0.833;   /* the sun's upper edge is above the horizon: between sunrise and sunset */
  }
  /* "Today" while the sun is up where the visitor is, "Tonight" after sunset */
  function TN() { return window.tsTN ? window.tsTN() : (sunUp(Date.now()) ? "Today" : "Tonight"); }
  var MV = (location.search.match(/[?&]mapview=(day|night)\b/) || [])[1];
  var DAY = MV ? MV === "day" : sunUp(Date.now());
  function setDay(on) {   /* switch a map that is already on screen (the page was left open over sunrise or sunset) */
    if (!root || on === DAY) return;
    DAY = on; if (on) dayCss();
    root.classList.toggle("day", on);
    var im = root.querySelector("svg.map image"); if (im) im.setAttribute("href", on ? "/homemap-day.webp?v=1" : "/homemap-night.webp?v=2");
    var cr = root.querySelector(".credit"); if (cr) cr.innerHTML = on ? "Map: Natural Earth &middot; Imagery: NASA Blue Marble" : "Map: Natural Earth &middot; Lights: NASA";
  }
  if (!MV) setInterval(function () { setDay(sunUp(Date.now())); }, 60000);
  function dayCss() {
    if (document.getElementById("tsMapDay")) return;
    var st = document.createElement("style"); st.id = "tsMapDay";
    st.textContent = "#tsMap.day .mbox{background:linear-gradient(180deg,#0b3d7a 0%,#2f78c4 22%,#8cc3ef 48%,#cfe6f8 70%)!important}" +
      "#tsMap.day .stage{background:#22588f}" +
      "#tsMap.day .haze{background:radial-gradient(ellipse 110% 55% at 50% -18%,rgba(255,255,255,.35),rgba(200,230,255,.12) 45%,transparent 70%)!important;box-shadow:inset 0 0 110px rgba(10,40,80,.25)!important}" +
      "#tsMap.day .limb{box-shadow:0 -4px 34px 8px rgba(255,255,255,.75),0 -1px 3px 1px rgba(255,255,255,.95),inset 0 14px 40px rgba(200,235,255,.55)}" +
      "#tsMap.day .r{stroke:rgba(255,255,255,.45)}#tsMap.day .r.dim{fill:rgba(255,255,255,.28)}#tsMap.day .r.soft{fill:rgba(255,255,255,.1);stroke:rgba(255,255,255,.7)}" +
      "#tsMap.day .credit{color:rgba(255,255,255,.85);text-shadow:0 1px 3px rgba(0,0,0,.6)}";
    document.head.appendChild(st);
  }

  function proj(lat, lon) {
    var r = P.F / Math.pow(Math.tan(Math.PI / 4 + lat * RAD / 2), P.n), t = P.n * (lon - P.l0) * RAD;
    return [(r * Math.sin(t) + P.ox) * P.S, (-(P.r0 - r * Math.cos(t)) + P.oy) * P.S];
  }
  function el(tag, attrs, html) { var e = document.createElement(tag); if (attrs) for (var a in attrs) e.setAttribute(a, attrs[a]); if (html != null) e.innerHTML = html; return e; }
  function sel(tag, attrs) { var e = document.createElementNS("http://www.w3.org/2000/svg", tag); if (attrs) for (var a in attrs) e.setAttribute(a, attrs[a]); return e; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  /* ---------- tonight's games from posted lineups ---------- */
  function buildTonight() {
    TON = [];
    var LD = window.L; if (!LD || typeof LD !== "object") return;
    var today = new Date().toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
    var seen = {};
    Object.keys(T).forEach(function (k) {
      var d = LD[k]; if (!d || !d.game) return;
      var g = String(d.game); if (!/^(Tonight|Today|Last game):/.test(g) || g.indexOf(today) < 0) return;
      var m = g.match(/<b>\s*(at|vs\.?)\s+([^<]+)<\/b>/i); if (!m) return;
      var opp = m[2].trim(), me = nm(k), away = /^at/i.test(m[1]);
      var ok2 = oppKey(opp, lgOf(k));
      var key = ok2 ? [k, ok2].sort().join("|") : [ap(me).split(" ").pop(), ap(opp).split(" ").pop()].sort().join("|");   /* one card per game, even when the two teams spell each other differently */
      if (seen[key]) return; seen[key] = 1;
      var A = away ? [k, me] : [ok2, opp], Hm = away ? [ok2, opp] : [k, me];
      TON.push({ k: k, g: T[k][2], lg: lgOf(k), a: A, h: Hm, txt: away ? me + " <i>at</i> " + esc(opp) : esc(opp) + " <i>at</i> " + me });
    });
    /* World Juniors: lineup blocks have no game line, so take today's games from the schedule and list each one
       once a lineup for either team has been posted today (the IIHF's home team is shown as the home side) */
    try {
      var D = WJD(), etd = new Date().toLocaleDateString("en-CA", { timeZone: "America/Toronto" });
      D.S.forEach(function (x) {
        if (x[0] !== etd || !D.T[x[2]] || !D.T[x[3]]) return;
        var hk = D.T[x[2]][0], gk = D.T[x[3]][0], posted = [gk, hk].filter(function (k) { return T[k] && LD[k] && LD[k].updated === today; });
        if (!posted.length) return;
        TON.push({ k: posted[0], g: "WJC", lg: "WJC", a: [gk, D.T[x[3]][1]], h: [hk, D.T[x[2]][1]], ms: Date.parse(x[0] + "T" + x[1] + ":00-05:00") || 0, txt: esc(D.T[x[3]][1]) + " <i>at</i> " + esc(D.T[x[2]][1]) });
      });
    } catch (e) {}
  }
  /* lower-case, with curly and straight apostrophes treated alike (Ottawa 67’s / 67's) */
  function ap(s) { return String(s).toLowerCase().replace(/[\u2018\u2019\u02bc`\u00b4]/g, "'").trim(); }
  function oppKey(name, lg) {
    var ks = Object.keys(T).filter(function (k) { return lgOf(k) === lg; }), n = ap(name);
    /* names other teams use for these teams in their game lines */
    if (/ntdp|national team development/.test(n)) { var ag = /18/.test(n) ? "ushl_usntdp18" : (/17/.test(n) ? "ushl_usntdp17" : ""); if (ag && T[ag]) return ag; }
    var AL = { "alaska fairbanks": "ncaa_alaska", "alaska-fairbanks": "ncaa_alaska", "alaska anchorage": "ncaa_alaskaanchorage" }; if (AL[n] && T[AL[n]]) return AL[n];
    for (var i = 0; i < ks.length; i++) if (ap(nm(ks[i])) === n) return ks[i];
    /* a city on its own ("vs Lincoln") matches the one team whose name starts with it */
    var pre = ks.filter(function (k) { return ap(nm(k)).indexOf(n + " ") === 0; }); if (pre.length === 1) return pre[0];
    var last = n.split(" ").pop(), hit = ks.filter(function (k) { return ap(nm(k)).split(" ").pop() === last; });
    if (hit.length === 1) return hit[0];
    var first = n.split(" ")[0]; hit = hit.filter(function (k) { return ap(nm(k)).indexOf(first) >= 0; });
    if (hit.length === 1) return hit[0];
    /* a shortened name ("Waterloo Black Hawk"): the one team in the league from that city */
    var city = ks.filter(function (k) { return ap(nm(k)).indexOf(first + " ") === 0; });
    return city.length === 1 ? city[0] : null;
  }
  function tonightFor(o, isConf) { return TON.filter(function (t) { return !o ? true : isConf ? t.g === o.id : t.lg === o.id; }); }

  /* ---------- CSS ---------- */
  var CSS =
    "html.maphome main,html.maphome #contactUs{display:none!important}" +
    "html.maphome header .wrap.brand,html.wideprev header .wrap.brand{max-width:none;padding-left:24px;padding-right:24px}@media (max-width:760px){html.maphome header .wrap.brand,html.wideprev header .wrap.brand{padding-left:12px;padding-right:12px}}" +
    "#tsMap{position:relative;max-width:none;margin:0 0 22px;padding:0;color:#e9f1f8;font-family:inherit}" +
    "#tsMap .mbox{position:relative;border-radius:0;overflow:hidden;border:0;border-bottom:1px solid #1d3349;background:#061226;height:calc(100vh - var(--hdrH,140px));min-height:540px;max-height:1100px}" +
    "#tsMap.stars .mbox{background:#02060d var(--stars) repeat}" +
    "#tsMap .planet{position:absolute;inset:0;overflow:hidden}" +
    "#tsMap .stage{position:absolute;inset:0;transform-origin:50% 75%;background:#061226}" +
    "#tsMap.tilted .stage{inset:-45% -30% -5% -30%}" +
    "#tsMap svg.map{position:absolute;inset:0;width:100%;height:100%;display:block}" +
    "#tsMap .limb{position:absolute;border-radius:50%;pointer-events:none;box-shadow:0 -3px 26px 5px rgba(110,190,255,.55),0 -1px 3px 1px rgba(190,230,255,.8),inset 0 10px 34px rgba(120,200,255,.42)}" +
    "#tsMap .haze{position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse 110% 55% at 50% -18%,rgba(90,175,255,.34),rgba(40,110,200,.12) 45%,transparent 70%);box-shadow:inset 0 0 90px rgba(0,0,0,.6)}" +
    "#tsMap.stars .haze{background:none;box-shadow:inset 0 0 110px rgba(0,0,0,.7)}" +
    "#tsMap .grid{position:absolute;inset:0;pointer-events:none;background-image:linear-gradient(rgba(120,170,220,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(120,170,220,.035) 1px,transparent 1px);background-size:48px 48px}" +
    "#tsMap .sweep{position:absolute;inset:0;pointer-events:none;overflow:hidden}#tsMap .sweep:before{content:'';position:absolute;top:-20%;bottom:-20%;width:30%;left:-40%;background:linear-gradient(100deg,transparent,rgba(140,200,255,.10),transparent);animation:tsSweep 7s linear infinite}" +
    "@keyframes tsSweep{0%{left:-40%}60%,100%{left:120%}}" +
    "#tsMap .lbox{position:absolute;left:0;right:0;height:9%;pointer-events:none;z-index:3}#tsMap .lbox.t{top:0;background:linear-gradient(#000,rgba(0,0,0,0))}#tsMap .lbox.b{bottom:0;background:linear-gradient(rgba(0,0,0,0),#000)}" +
    "#tsMap .r{fill:rgba(0,0,0,0);stroke:rgba(140,195,240,.16);stroke-width:1;vector-effect:non-scaling-stroke;transition:fill .25s,stroke .25s}" +
    "#tsMap .r.mine{cursor:pointer}" +
    "#tsMap .r.on{fill:var(--hc);fill-opacity:.3;stroke:var(--hc);stroke-opacity:.9;stroke-width:1.6}" +
    "#tsMap .r.soft{fill:rgba(140,190,255,.06);stroke:rgba(160,210,255,.35)}#tsMap .r.dim{fill:rgba(2,8,18,.5)}" +
    "#tsMap .ov{position:absolute;inset:0;pointer-events:none;z-index:4}" +
    "#tsMap svg.lines{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:4;overflow:visible}" +
    "#tsMap .arc{fill:none;stroke-width:1.6;stroke-linecap:round;stroke-dasharray:1200;stroke-dashoffset:1200;animation:tsDraw 1.1s ease-out forwards;opacity:.85}" +
    "@keyframes tsDraw{to{stroke-dashoffset:0}}" +
    "#tsMap .arcdot{animation:tsPop .5s ease-out both}@keyframes tsPop{from{opacity:0;r:0}to{opacity:1}}" +
    /* classic labels */
    "#tsMap .lab{position:absolute;transform:translate(-50%,-50%);pointer-events:auto;cursor:pointer;background:none;border:0;padding:6px 10px;color:#fff;text-align:center;font:inherit;transition:opacity .3s}" +
    "#tsMap .lab .ring{display:block;width:16px;height:16px;margin:0 auto 4px;border-radius:50%;border:2px solid rgba(255,255,255,.85);box-shadow:0 0 0 4px rgba(255,255,255,.12),0 0 14px var(--hc);background:radial-gradient(circle,var(--hc) 0 35%,transparent 40%)}" +
    "#tsMap .lab b{display:block;white-space:nowrap;font-weight:800;font-style:italic;letter-spacing:.06em;font-size:clamp(15px,2vw,24px);text-shadow:0 2px 6px rgba(0,0,0,.8);text-transform:uppercase}" +
    "#tsMap .lab small{display:block;font-size:11px;opacity:0;letter-spacing:.04em;color:#cfe0ee;text-shadow:0 1px 4px #000;transition:opacity .2s;white-space:nowrap}" +
    "#tsMap .lab.hot small{opacity:1}#tsMap .lab.hot .ring{border-color:#fff;box-shadow:0 0 0 6px rgba(255,255,255,.18),0 0 22px var(--hc)}" +
    "#tsMap .lab.c b{font-size:clamp(13px,1.6vw,19px)}" +
    /* badges */
    "#tsMap .bd{position:relative;display:flex;align-items:center;justify-content:center;margin:0 auto;background:#fff;transition:transform .2s,box-shadow .2s}" +
    "#tsMap .bd img{max-width:78%;max-height:70%;display:block}#tsMap .bd .tx{font-weight:900;font-style:italic;color:#0b1a2c;font-size:15px}" +
    "#tsMap .bd:after{content:'';position:absolute;inset:-3px;border-radius:inherit;border:2px solid var(--hc);animation:tsPulse 2.6s ease-out infinite;animation-delay:var(--dl,0s);pointer-events:none}" +
    "@keyframes tsPulse{0%{transform:scale(1);opacity:.9}100%{transform:scale(1.7);opacity:0}}" +
    "#tsMap .b-round .bd{width:var(--bs);height:var(--bs);border-radius:50%;box-shadow:0 0 0 3px var(--hc),0 0 22px 4px var(--hc),0 6px 14px rgba(0,0,0,.6)}" +
    "#tsMap .b-tile .bd{width:calc(var(--bs)*1.35);height:calc(var(--bs)*.8);border-radius:10px;box-shadow:inset 0 -4px 0 var(--hc),0 0 18px rgba(0,0,0,.5),0 0 16px var(--hc)}" +
    "#tsMap .b-glass .bd{width:var(--bs);height:var(--bs);border-radius:50%;background:radial-gradient(circle at 50% 35%,rgba(255,255,255,.98),rgba(225,236,248,.92));box-shadow:0 0 0 2px rgba(255,255,255,.7),0 0 30px 8px var(--hc)}" +
    "#tsMap .lab .bdn{display:block;margin-top:7px;font-weight:800;font-size:13px;letter-spacing:.08em;text-transform:uppercase;text-shadow:0 2px 6px #000;white-space:nowrap}" +
    "#tsMap .lab:hover .bd,#tsMap .lab.hot .bd,#tsMap .lab:focus-visible .bd{transform:scale(1.14)}#tsMap .lab:focus-visible{outline:none}" +
    "#tsMap .dot{position:absolute;width:5px;height:5px;margin:-2.5px 0 0 -2.5px;border-radius:50%;background:var(--hc);box-shadow:0 0 6px var(--hc);opacity:.75}" +
    "#tsMap.lively .dot{animation:tsTw var(--du,3s) ease-in-out infinite;animation-delay:var(--dl,0s)}@keyframes tsTw{0%,100%{opacity:.3;transform:scale(.7)}50%{opacity:1;transform:scale(1.35)}}" +
    /* team logos */
    "#tsMap .tm{position:absolute;width:var(--s);height:var(--s);margin:calc(var(--s)/-2) 0 0 calc(var(--s)/-2);padding:0;border:0;background:none;pointer-events:auto;cursor:pointer;opacity:0;transform:scale(.6);transition:opacity .35s,transform .25s;filter:drop-shadow(0 2px 5px rgba(0,0,0,.7))}" +
    "#tsMap .tm.in{opacity:1;transform:scale(1)}#tsMap .tm.in:hover,#tsMap .tm.in:focus-visible{transform:scale(1.25);z-index:5;outline:none}" +
    "#tsMap .tm img{width:100%;height:100%;object-fit:contain;display:block}" +
    "#tsMap .tm .ini{display:flex;width:100%;height:100%;border-radius:50%;align-items:center;justify-content:center;font-weight:800;font-size:12px;border:2px solid #fff}" +
    "#tsMap .tm.off{cursor:default}#tsMap .tm.off:hover{transform:scale(1)}" +
    "#tsMap .tip{position:absolute;pointer-events:none;background:rgba(6,14,24,.92);border:1px solid #2c4760;border-radius:8px;padding:5px 9px;font-size:13px;font-weight:600;white-space:nowrap;transform:translate(-50%,calc(-100% - 10px));opacity:0;transition:opacity .15s;z-index:9}" +
    "#tsMap .tip.on{opacity:1}" +
    /* top bar */
    "#tsMap .top{position:absolute;left:16px;top:14px;right:16px;display:flex;align-items:center;gap:10px;z-index:6;pointer-events:none}" +
    "#tsMap .back{pointer-events:auto;display:none;border:1px solid #3a5875;background:rgba(10,22,36,.85);color:#fff;border-radius:999px;padding:6px 12px;font:inherit;font-size:14px;font-weight:600;cursor:pointer}" +
    "#tsMap .back:hover{background:#18324c}" +
    "#tsMap .crumb{font-weight:800;font-style:italic;letter-spacing:.05em;text-transform:uppercase;font-size:clamp(15px,2.2vw,26px);text-shadow:0 2px 8px #000}" +
    "#tsMap .crumb span{display:block;font-size:12px;font-style:normal;font-weight:600;letter-spacing:.03em;text-transform:none;color:#a9c0d4}" +
    /* panel */
    "#tsMap .panel{z-index:7;color:#e9f1f8;background:linear-gradient(160deg,rgba(18,36,58,.86),rgba(6,14,26,.9));border:1px solid rgba(120,180,235,.28);border-radius:14px;box-shadow:0 12px 34px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.08);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);padding:16px 16px 14px;overflow:auto}" +
    "#tsMap .panel.p-side{position:absolute;left:16px;top:64px;bottom:46px;width:280px;display:flex;flex-direction:column;overflow:hidden}#tsMap .panel.p-side .pm,#tsMap .panel.p-side .go,#tsMap .panel.p-side>.sub{flex:0 0 auto}#tsMap .panel.p-side .pb{flex:0 1 auto;min-height:60px;overflow-y:auto;margin-right:-10px;padding-right:10px;scrollbar-width:thin;scrollbar-color:rgba(160,200,240,.35) transparent}#tsMap .panel .pb::-webkit-scrollbar{width:6px}#tsMap .panel .pb::-webkit-scrollbar-thumb{background:rgba(160,200,240,.35);border-radius:3px}#tsMap .panel.p-bar .pb{max-height:100%;overflow-y:auto}" +
    "#tsMap .panel.p-card{position:absolute;left:16px;bottom:16px;width:330px;max-height:55%}" +
    "#tsMap .panel.p-bar{position:absolute;left:0;right:0;bottom:0;border-radius:0;border-width:1px 0 0;max-height:34%;display:grid;grid-template-columns:auto 1fr auto;gap:18px;align-items:center;padding:12px 22px;background:linear-gradient(rgba(4,10,20,.6),rgba(0,0,0,.92))}" +
    "#tsMap .panel.p-below{position:relative;margin-top:12px}" +
    "#tsMap .panel .pl{height:64px;display:flex;align-items:center;margin-bottom:10px}#tsMap .panel .pl img{max-height:64px;max-width:150px;background:#fff;border-radius:10px;padding:6px 10px;box-shadow:0 0 18px var(--hc)}" +
    "#tsMap .panel.p-bar .pl{margin:0}" +
    "#tsMap .panel h3{margin:0 0 2px;font-size:19px;font-weight:800;font-style:italic;letter-spacing:.03em;text-transform:uppercase}" +
    "#tsMap .panel .sub{color:#a9c0d4;font-size:13px;margin:0 0 10px}" +
    "#tsMap .panel .st{display:flex;gap:10px;margin:0 0 12px}#tsMap .panel .st div{flex:1;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08);border-radius:10px;padding:7px 9px}#tsMap .panel .st b{display:block;font-size:22px;line-height:1.1;color:#fff}#tsMap .panel .st span{font-size:11px;color:#a9c0d4;text-transform:uppercase;letter-spacing:.06em}" +
    "#tsMap .panel h4{margin:6px 0 6px;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#ffcf6b}" +
    "#tsMap .panel ul{list-style:none;margin:0;padding:0}#tsMap .panel li button{display:flex;align-items:center;gap:8px;width:100%;text-align:left;background:none;border:0;border-radius:8px;color:#e9f1f8;font:inherit;font-size:13.5px;padding:6px 6px;cursor:pointer}" +
    "#tsMap .panel li button:hover{background:rgba(255,255,255,.07)}#tsMap .panel li img{width:24px;height:24px;object-fit:contain}#tsMap .panel li i{color:#8fa6ba;font-style:normal}" +
    "#tsMap .panel li button.gm{display:block;padding:7px 8px;border-bottom:1px solid rgba(255,255,255,.06);border-radius:8px}#tsMap .panel li:last-child button.gm{border-bottom:0}#tsMap .panel .gr{display:flex;align-items:center;gap:9px;line-height:1.25;padding:2px 0}#tsMap .panel .gr .nl{width:24px;height:24px;flex:0 0 24px}#tsMap .panel .gr img{flex:0 0 24px}#tsMap .panel .gr .tn{flex:1 1 auto}#tsMap .panel .gr .ha{flex:0 0 auto;font-style:normal;font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:#8fa6ba;margin-left:8px}#tsMap .panel .gt{display:block;margin:0 0 3px 33px;font-size:12px;font-weight:600;letter-spacing:.04em;color:#ffcf6b}" +
    "#tsMap .panel .none{color:#8fa6ba;font-size:13px;margin:4px 0 8px}" +
    "#tsMap .panel .go{margin-top:12px;width:100%;border:0;border-radius:10px;padding:10px 12px;font:inherit;font-weight:800;font-size:15px;color:#08121f;background:var(--hc,#ffcf6b);cursor:pointer;box-shadow:0 0 18px var(--hc)}#tsMap .panel .go:hover{filter:brightness(1.1)}" +
    "#tsMap .panel.p-bar .go{width:auto;margin:0;white-space:nowrap}#tsMap .panel.p-bar ul{display:flex;flex-wrap:wrap;gap:2px 14px}#tsMap .panel.p-bar h4{margin-top:0}" +
    /* chips + looks */
    "#tsMap .chips{display:none!important;flex-wrap:wrap;gap:8px;justify-content:center;margin:12px 0 0}" +
    "#tsMap .chips button{border:1px solid #2f4a64;background:#0f1d2c;color:#e9f1f8;border-radius:999px;padding:8px 14px;font:inherit;font-weight:700;font-size:14px;cursor:pointer;display:inline-flex;align-items:center;gap:7px}" +
    "#tsMap .chips button i{width:9px;height:9px;border-radius:50%;background:var(--hc);box-shadow:0 0 8px var(--hc)}" +
    "#tsMap .chips button:hover,#tsMap .chips button.hot{border-color:var(--hc);background:#15283c}" +
    "#tsMap .looks{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;align-items:center;margin:14px 0 0;font-size:13px;color:#9fb6ca}" +
    "#tsMap .looks button{border:1px solid #2f4a64;background:none;color:#cfe0ee;border-radius:999px;padding:5px 12px;font:inherit;font-size:13px;cursor:pointer}#tsMap .looks button.on{background:#e9f1f8;color:#08121f;border-color:#e9f1f8;font-weight:700}" +
    "#tsMap .skip{display:block;text-align:center;margin:10px auto 0;color:#9fb6ca;font-size:14px;background:none;border:0;cursor:pointer;font:inherit;text-decoration:underline}" +
    "#tsMap .credit{position:absolute;right:16px;bottom:16px;line-height:1.3;font-size:10px;color:#5d7891;pointer-events:none;z-index:5}" +
    "#tsMap .panel.p-below{margin:12px 10px 0}#tsMap .top{left:24px;right:24px;top:18px}" +
    "@media (max-width:760px){#tsMap{padding:0}#tsMap .mbox{height:72vh;min-height:400px}#tsMap .top{left:12px;right:12px;top:12px}#tsMap .lab small{display:none}#tsMap .lab .bdn{font-size:11px}#tsMap .lab.b-round.cf .bdn,#tsMap .lab.b-tile.cf .bdn,#tsMap .lab.b-glass.cf .bdn{display:none}}";

  function addCss() { var o = document.getElementById("tsMapCss"); if (o) o.remove(); var s = el("style", { id: "tsMapCss" }); s.textContent = CSS; document.head.appendChild(s); }
  function starsURL() {
    var c = document.createElement("canvas"); c.width = 400; c.height = 300; var x = c.getContext("2d");
    for (var i = 0; i < 140; i++) { var a = Math.random(); x.fillStyle = "rgba(255,255,255," + (0.15 + a * 0.7).toFixed(2) + ")"; x.beginPath(); x.arc(Math.random() * 400, Math.random() * 300, a > 0.93 ? 1.3 : 0.6, 0, 7); x.fill(); }
    return c.toDataURL();
  }
  function wide() { return BW >= 760; }

  /* ---------- build ---------- */
  function build() {
    addCss();
    root = el("section", { id: "tsMap", "aria-label": "Choose a league on the map" });
    if (DAY) dayCss();
    root.className = (DAY ? "day " : "") + (LK.stars ? "stars " : "") + (LK.tilt[0] ? "tilted " : "") + (LOOK !== "classic" ? "lively" : "");
    if (LK.stars) root.style.setProperty("--stars", "url(" + starsURL() + ")");
    box = el("div", { class: "mbox" });
    planet = el("div", { class: "planet" });
    stage = el("div", { class: "stage" });
    svg = sel("svg", { class: "map", preserveAspectRatio: "none" });
    var nimg = sel("image", { href: DAY ? "/homemap-day.webp?v=1" : "/homemap-night.webp?v=2", x: -500, y: -300, width: M.proj.W + 1000, height: M.proj.H + 700, preserveAspectRatio: "none" });
    landG = sel("g");
    for (var k in M.regions) landG.appendChild(sel("path", { class: "r", d: M.regions[k], "data-r": k }));
    svg.appendChild(nimg); svg.appendChild(landG); stage.appendChild(svg); planet.appendChild(stage);
    box.appendChild(planet);
    if (LK.grid) box.appendChild(el("div", { class: "grid" }));
    if (LK.sweep) box.appendChild(el("div", { class: "sweep" }));
    box.appendChild(el("div", { class: "haze" }));
    if (LK.curve) {
      var c = LK.curve;
      planet.style.clipPath = "ellipse(" + c[0] + "% " + c[1] + "% at 50% " + c[2] + "%)";
      var limb = el("div", { class: "limb" });
      limb.style.cssText = "left:" + (50 - c[0]) + "%;width:" + (2 * c[0]) + "%;top:" + (c[2] - c[1]) + "%;height:" + (2 * c[1]) + "%";
      box.appendChild(limb);
    }
    if (LK.letterbox) { box.appendChild(el("div", { class: "lbox t" })); box.appendChild(el("div", { class: "lbox b" })); }
    lines = sel("svg", { class: "lines" });
    lines.innerHTML = '<defs><filter id="tsGl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs><g class="lead"></g><g class="arcs" filter="url(#tsGl)"></g>';
    ov = el("div", { class: "ov" });
    tip = el("div", { class: "tip" }); ov.appendChild(tip);
    var top = el("div", { class: "top" });
    backBtn = el("button", { class: "back", type: "button" }, "&larr; Back");
    crumb = el("div", { class: "crumb" });
    top.appendChild(backBtn); top.appendChild(crumb);
    box.appendChild(lines); box.appendChild(ov); box.appendChild(top);
    box.appendChild(el("div", { class: "credit" }, DAY ? "Map: Natural Earth &middot; Imagery: NASA Blue Marble" : "Map: Natural Earth &middot; Lights: NASA"));
    root.appendChild(box);
    if (LK.panel) { panel = el("div", { class: "panel" }); root.appendChild(panel); } else panel = null;
    chips = el("div", { class: "chips" }); root.appendChild(chips);
    looksEl = el("div", { class: "looks" }, "<span>Map look:</span>");
    Object.keys(LOOKS).forEach(function (id) {
      var b = el("button", { type: "button", class: id === LOOK ? "on" : "" }, LOOKS[id].name);
      b.addEventListener("click", function () { setLook(id); });
      looksEl.appendChild(b);
    });
    if (/[?&]look=/.test(location.search)) root.appendChild(looksEl);
    var skip = el("button", { class: "skip", type: "button" }, "Skip the map and go to lineups");
    var hdr = document.querySelector("header");
    hdr.parentNode.insertBefore(root, hdr.nextSibling);

    backBtn.addEventListener("click", goBack);
    skip.addEventListener("click", function () { hide(true); });
    landG.addEventListener("click", function (e) {
      var r = e.target.getAttribute && e.target.getAttribute("data-r"); if (!r || state.lv !== 0) return;
      var l = ownerOf(r); if (l) pick(l);
    });
    /* region hover disabled: the side panel only switches when a league icon is hovered */
    landG.addEventListener("mouseleave", function () { hovL = null; if (state.lv === 0) highlight(null); });
  }
  function placePanel() {
    if (!panel) return;
    var cls = "panel " + (wide() ? "p-" + LK.panel : "p-below");
    panel.className = cls;
    if (wide()) { if (panel.parentNode !== box) box.appendChild(panel); }
    else if (panel.parentNode !== root || panel.nextSibling !== chips) root.insertBefore(panel, chips);
  }
  function setLook(id) {
    if (!LOOKS[id] || id === LOOK) return;
    LOOK = id; LK = LOOKS[id];
    try { localStorage.setItem("tsMapLook", id); } catch (e) {}
    var vis = root.style.display !== "none";
    stopDrift(); cancelAnimationFrame(anim); root.remove(); cur = null;
    build(); if (vis) show(); else root.style.display = "none";
  }

  function ownerOf(r) { for (var i = 0; i < L.length; i++) if (L[i].own.indexOf(r) >= 0) return L[i]; return null; }

  /* ---------- geometry ---------- */
  function measure() {
    var hd = document.querySelector("header"); if (hd) root.style.setProperty("--hdrH", hd.offsetHeight + "px");
    BW = box.clientWidth; BH = box.clientHeight;
    placePanel();
    W = stage.offsetWidth; H = stage.offsetHeight; SX = stage.offsetLeft; SY = stage.offsetTop;
    ORX = W * 0.5; ORY = H * 0.75;
  }
  function tiltNow() { return cur ? cur[4] : 0; }
  function scr(x, y, v) {
    v = v || cur;
    var sx = (x - v[0]) / v[2] * W, sy = (y - v[1]) / v[3] * H, a = v[4] * RAD;
    if (!a) return [SX + sx, SY + sy];
    var dx = sx - ORX, dy = sy - ORY, y2 = dy * Math.cos(a), z = dy * Math.sin(a), k = PERS / (PERS - z);
    return [SX + ORX + dx * k, SY + ORY + y2 * k];
  }
  function inv(bx, by, tilt) { // box px -> stage px
    var a = tilt * RAD, t = by - SY - ORY;
    if (!a) return [bx - SX, by - SY, 1];
    var dy = t * PERS / (Math.cos(a) * PERS + t * Math.sin(a)), k = PERS / (PERS - dy * Math.sin(a));
    return [ORX + (bx - SX - ORX) / k, ORY + dy, k];
  }
  function visRect() {
    var x0 = 16, x1 = BW - 16, y0 = 72, y1 = BH - 18;
    if (panel && wide()) {
      if (LK.panel === "side") x0 = 16 + 280 + 20;
      if (LK.panel === "bar") y1 = BH - Math.min(BH * 0.34, 150) - 10;
      if (LK.panel === "card") x0 = 16 + 330 + 16;
    }
    if (LK.curve) y0 = Math.max(y0, BH * (LK.curve[2] - LK.curve[1]) / 100 + 46);
    if (LK.letterbox) { y0 = Math.max(y0, BH * 0.1); }
    return [x0, y0, x1, y1];
  }
  function fit(pts, pad, minW, tilt) {
    var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    pts.forEach(function (p) { x0 = Math.min(x0, p[0]); y0 = Math.min(y0, p[1]); x1 = Math.max(x1, p[0]); y1 = Math.max(y1, p[1]); });
    var bw = Math.max(x1 - x0, minW || 0), bh = Math.max(y1 - y0, (minW || 0) * 0.5), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    bw *= 1 + pad * 2; bh *= 1 + pad * 2;
    var R = visRect(), mid = (R[0] + R[2]) / 2;
    var top = inv(mid, R[1], tilt), bot = inv(mid, R[3], tilt), botR = inv(R[2], R[3], tilt);
    var rw = 2 * Math.abs(botR[0] - bot[0]), rh = bot[1] - top[1], rcx = bot[0], rcy = (top[1] + bot[1]) / 2;
    var s = Math.min(rw / bw, rh / bh);
    var vw = W / s, vh = H / s;
    return [cx - rcx / s, cy - rcy / s, vw, vh, tilt];
  }
  var AKP = null;
  function hugAlaska(v) {
    if (!AKP) { AKP = []; var n = (M.regions.AK || "").match(/-?[\d.]+/g) || []; for (var i = 0; i + 1 < n.length; i += 2) { var x = +n[i], y = +n[i + 1]; if (x > -50) AKP.push([x, y]); } }
    if (!AKP.length) return;
    var goal = visRect()[0] + 14;
    for (var it = 0; it < 6; it++) {
      var mn = 1e9; for (var j = 0; j < AKP.length; j++) { var s = scr(AKP[j][0], AKP[j][1], v); if (s[0] < mn) mn = s[0]; }
      v[0] += (mn - goal) * v[2] / W * 0.9;
    }
  }
  function teamsOf(id, isConf) { return Object.keys(T).filter(function (k) { return isConf ? T[k][2] === id : lgOf(k) === id; }); }
  function target() {
    var tl = LK.tilt[state.lv === 0 ? 0 : 1] * (wide() ? 1 : 0.55);
    if (state.lv === 0) {
      var pts = (LK.topPts || [[64, -166], [69, -100], [56, -57], [25.5, -80], [31, -118]]).map(function (a) { return proj(a[0], a[1]); });
      var v0 = fit(pts, 0.0, 0, tl);
      if (panel && wide() && LK.panel === "side") hugAlaska(v0);
      return v0;
    }
    var ks = state.cf ? teamsOf(state.cf.id, true) : teamsOf(state.lg.id);
    if (state.lv === 1 && state.lg.id === "NCAA") ks = ks.filter(function (k) { return T[k][0] < 55; });
    var pts2 = ks.map(function (k) { return proj(T[k][0], T[k][1]); });
    if (state.lv === 1 && state.lg.id === "NCAA") CONF.forEach(function (c) { pts2.push(proj(c.at[0], c.at[1])); });
    return fit(pts2, state.cf && state.cf.id === "NCAA_IND" ? 0.08 : 0.14, 160, tl);
  }
  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function setView(to, ms, done) {
    cancelAnimationFrame(anim); stopDrift();
    if (!cur || !ms) { cur = to; base = to.slice(); apply(); if (done) done(); startDrift(); return; }
    var from = cur.slice(), t0 = performance.now();
    (function step(now) {
      var t = Math.min(1, (now - t0) / ms), e = ease(t);
      cur = from.map(function (v, i) { return v + (to[i] - v) * e; });
      apply();
      if (t < 1) anim = requestAnimationFrame(step); else { base = to.slice(); if (done) done(); startDrift(); }
    })(t0);
  }
  function apply() {
    svg.setAttribute("viewBox", cur.slice(0, 4).join(" "));
    stage.style.transform = cur[4] ? "perspective(" + PERS + "px) rotateX(" + cur[4].toFixed(3) + "deg)" : "none";
    var items = ov.querySelectorAll("[data-x]");
    for (var i = 0; i < items.length; i++) {
      var it = items[i], s = scr(+it.getAttribute("data-x"), +it.getAttribute("data-y"));
      it.style.left = (s[0] + (+it.getAttribute("data-dx") || 0)) + "px"; it.style.top = (s[1] + (+it.getAttribute("data-dy") || 0)) + "px";
    }
    if (arcFor) drawArcs(arcFor, true);
  }
  function startDrift() {
    if (!LK.drift || state.lv !== 0 || !base) return;
    var t0 = performance.now(), b = base.slice();
    (function f(now) {
      var t = (now - t0) / 1000;
      cur = [b[0] + Math.sin(t / 7) * b[2] * 0.018, b[1] + Math.sin(t / 9 + 1) * b[3] * 0.012, b[2], b[3], b[4] + Math.sin(t / 11) * 2.2];
      apply(); drift = requestAnimationFrame(f);
    })(t0);
  }
  function stopDrift() { cancelAnimationFrame(drift); drift = 0; }

  /* ---------- highlight + arcs + panel ---------- */
  function highlight(o, isConf) {
    var on = o ? o.foot : [], ps = landG.children;
    for (var i = 0; i < ps.length; i++) {
      var r = ps[i].getAttribute("data-r");
      ps[i].classList.toggle("on", on.indexOf(r) >= 0);
      ps[i].style.setProperty("--hc", o ? o.col : "");
      ps[i].classList.toggle("mine", state.lv === 0 && !!ownerOf(r));
    }
    [].forEach.call(ov.querySelectorAll(".lab"), function (b) { b.classList.toggle("hot", !!o && b.getAttribute("data-id") === o.id && b.getAttribute("data-n") === o.name); });
    [].forEach.call(chips.querySelectorAll("button"), function (b) { b.classList.toggle("hot", !!o && b.getAttribute("data-n") === o.name); });
    if (LOOK !== "classic") { arcFor = o ? { o: o, c: !!isConf } : null; drawArcs(arcFor, false); }
    if (o) setPanel(o, !!isConf, true);
  }
  function drawArcs(a, keep) {
    var g = lines.querySelector(".arcs");
    if (!a) { g.innerHTML = ""; return; }
    var o = a.o, ks = (a.c ? teamsOf(o.id, true) : teamsOf(o.id)).filter(function (k) { return !dis(k) && T[k][0] < 58; });
    var src = proj(o.at[0], o.at[1]), s0 = scr(src[0], src[1]);
    if (!keep || g.children.length !== ks.length * 2) {
      g.innerHTML = "";
      ks.forEach(function (k, i) {
        var p = sel("path", { class: "arc", stroke: o.col }); p.style.animationDelay = (i * 0.025) + "s";
        var d = sel("circle", { class: "arcdot", r: 2.6, fill: "#fff" }); d.style.animationDelay = (0.6 + i * 0.025) + "s";
        g.appendChild(p); g.appendChild(d);
      });
    }
    ks.forEach(function (k, i) {
      var q = proj(T[k][0], T[k][1]), s1 = scr(q[0], q[1]);
      var mx = (s0[0] + s1[0]) / 2, my = (s0[1] + s1[1]) / 2, dist = Math.hypot(s1[0] - s0[0], s1[1] - s0[1]);
      g.children[i * 2].setAttribute("d", "M" + s0[0].toFixed(1) + " " + s0[1].toFixed(1) + "Q" + mx.toFixed(1) + " " + (my - dist * 0.28).toFixed(1) + " " + s1[0].toFixed(1) + " " + s1[1].toFixed(1));
      g.children[i * 2 + 1].setAttribute("cx", s1[0].toFixed(1)); g.children[i * 2 + 1].setAttribute("cy", s1[1].toFixed(1));
    });
  }
  function gameList(list) {
    if (!list.length) return '<p class="none">No lineups posted for ' + TN().toLowerCase() + ' yet.</p>';
    /* earliest start first; games that are over go to the bottom */
    list = list.map(function (t, i) { return { t: t, i: i, ms: t.ms || gtGet(t.h) || gtGet(t.a), f: gtFin(t.h) || gtFin(t.a) ? 1 : 0 }; }).sort(function (a, b) { return (a.f - b.f) || ((a.ms || 9e15) - (b.ms || 9e15)) || (a.i - b.i); });
    return "<ul>" + list.map(function (x) {
      var t = x.t;
      var row = function (p, at) { var src = p[0] && window.tsLG && window.tsLG[p[0]]; if (!src && p[0] && typeof WJC_FLAG !== "undefined" && WJC_FLAG[p[0]]) { var fm = String(WJC_FLAG[p[0]]).match(/src="([^"]+)"/); if (fm) src = fm[1]; } return '<span class="gr">' + (src ? '<img alt="" src="' + src + '">' : '<span class="nl"></span>') + '<span class="tn">' + esc(p[0] ? nm(p[0]) : p[1]) + '</span><em class="ha">' + (at ? "Home" : "Away") + "</em></span>"; };
      var ms = x.ms;
      return '<li><button type="button" class="gm" data-k="' + t.k + '">' + (ms || x.f ? '<span class="gt">' + (x.f ? "Final" : esc(gtFmt(ms)) + (ms && ms <= Date.now() && Date.now() - ms < 14400000 ? ' · <span style="white-space:nowrap">In Progress</span>' : "")) + "</span>" : "") + row(t.a, false) + row(t.h, true) + "</button></li>";
    }).join("") + "</ul>";
  }
  /* ---------- real number of games today (from the league schedules), shown in the panel ---------- */
  var GT = {}, GT_DAY = "", GT_LAST = null, GTM = {}, GTF = {}, GT_AT = 0;
  /* start times for today's games (from the same schedule feeds), shown in the visitor's own time zone */
  function tnm(s) { s = String(s || ""); if (s.normalize) s = s.normalize("NFD").replace(/[\u0300-\u036f]/g, ""); return ap(s).replace(/[^a-z0-9 ]/g, "").replace(/\s+/g, " ").trim(); }
  function gtPut(name, ms, fin) { var a = tnm(name); if (!a || isNaN(ms)) return; var b = "n:" + a.split(" ").pop(); GTM[a] = GTM[b] = ms; GTF[a] = GTF[b] = !!fin; }
  function gtGet(p) { var n = tnm(p[0] ? nm(p[0]) : p[1]); return (p[0] && GTM["k:" + p[0]]) || GTM[n] || GTM["n:" + n.split(" ").pop()] || 0; }
  function gtFin(p) { var n = tnm(p[0] ? nm(p[0]) : p[1]), k = p[0] && GTF["k:" + p[0]]; if (k != null && p[0] && ("k:" + p[0]) in GTF) return !!k; if (n in GTF) return GTF[n]; return !!GTF["n:" + n.split(" ").pop()]; }
  function gtFmt(ms) { try { return new Date(ms).toLocaleTimeString(undefined, { hour: "numeric", minute: "2-digit", timeZoneName: "short" }); } catch (e) { return new Date(ms).toLocaleTimeString(); } }
  function gtDay() { var p = {}; new Intl.DateTimeFormat("en-CA", { timeZone: "America/Toronto", year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; }); return p.year + "-" + p.month + "-" + p.day; }
  function gtN(o, isConf) { if (!o) return null; if (isConf) return GT.__nc ? (GT["c:" + o.id] || 0) : null; return GT[o.id] != null ? GT[o.id] : null; }
  /* HockeyTech's scorebar only moves to the new day later in the morning, so ask for 2 days ahead and pick out today by date */
  function gtLoad() {
    var day = gtDay(); if (GT_DAY === day && Date.now() - GT_AT < 240000) return; /* re-check every few minutes so finished games drop to the bottom */
    if (GT_DAY !== day) { GT = {}; GTM = {}; GTF = {}; } GT_DAY = day; GT_AT = Date.now();
    /* World Juniors: count today's games from the tournament schedule (no live feed for it) */
    try { GT.WJC = WJD().S.filter(function (x) { return x[0] === day; }).length; } catch (e) {}
    try { gtWJ(day); } catch (e) {}
    function redraw() { if (GT_LAST && GT_DAY === day) setPanel.apply(null, GT_LAST); }
    var HTK = { OHL: ["ohl", "f1aa699db3d81487"], WHL: ["whl", "f1aa699db3d81487"], QMJHL: ["lhjmq", "f1aa699db3d81487"], USHL: ["ushl", "e828f89b243dc43f"], PWHL: ["pwhl", "446521baf8c38984"] };
    if (typeof window.scJsonp === "function") Object.keys(HTK).forEach(function (id) {
      window.scJsonp("https://lscluster.hockeytech.com/feed/index.php?feed=modulekit&view=scorebar&numberofdaysahead=2&numberofdaysback=1&key=" + HTK[id][1] + "&client_code=" + HTK[id][0] + "&lang=en&fmt=json").then(function (d) {
        var list = ((d && (d.SiteKit || d).Scorebar)) || [], td = list.filter(function (x) { return x.Date === day; }); GT[id] = td.length;
        td.forEach(function (x) { var ms = Date.parse(x.GameDateISO8601 || ""); var fin = String(x.GameStatus) === "4" || /final/i.test(x.GameStatusString || ""); gtPut(x.HomeLongName, ms, fin); gtPut(x.VisitorLongName, ms, fin); }); redraw();
      }).catch(function () {});
    });
    fetch("https://raw.githubusercontent.com/TopSixHockey/top-six-fantasy/live/ncaa_live.json?t=" + Date.now(), { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (j) {
      var map = window.NCSEO || {}, rev = {}, n = 0; Object.keys(map).forEach(function (k) { rev[map[k]] = k; });
      (j.games || []).forEach(function (g) {
        if (g.date !== day) return; n++;
        if (g.start) (g.teams || []).forEach(function (t) { var k = rev[t.seo]; if (k) { GTM["k:" + k] = g.start * 1000; GTF["k:" + k] = g.state === "F"; } });
        var cs = {}; (g.teams || []).forEach(function (t) { var k = rev[t.seo]; if (k && T[k]) cs[T[k][2]] = 1; });
        Object.keys(cs).forEach(function (c) { GT["c:" + c] = (GT["c:" + c] || 0) + 1; });
      });
      GT.NCAA = n; GT.__nc = 1; redraw();
    }).catch(function () {});
  }
  /* World Juniors: finished / in-progress state from the IIHF feed (copied to the live-wjc branch) */
  function gtWJ(day) {
    fetch("https://raw.githubusercontent.com/TopSixHockey/top-six-fantasy/live-wjc/wjc_live.json?t=" + Date.now(), { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (j) {
      var WT = WJD().T;
      (j.games || []).forEach(function (x) {
        var d = Date.parse(x.d) || 0; if (!d) return;
        var dd = ""; try { dd = new Date(d).toLocaleDateString("en-CA", { timeZone: "America/Toronto" }); } catch (e) {}
        if (dd !== day) return;
        var fin = x.st !== "scheduled" && x.st !== "inPlay";
        [x.h, x.g].forEach(function (c) { var t = WT[c]; if (t) { if (!GTM["k:" + t[0]]) GTM["k:" + t[0]] = d; GTF["k:" + t[0]] = fin; } });
      });
      if (GT_LAST && GT_DAY === day) setPanel.apply(null, GT_LAST);
    }).catch(function () {});
  }
  setInterval(function () { if (GT_LAST && !document.hidden) gtLoad(); }, 300000);
  function setPanel(o, isConf, canEnter) {
    if (!panel) return;
    GT_LAST = [o, isConf, canEnter]; gtLoad();
    var html, list;
    if (!o) {
      list = tonightFor(null);
      html = '<div class="pm"><h3>' + TN() + '</h3><p class="sub">' + (list.length ? list.length + " game" + (list.length === 1 ? "" : "s") + " with lineups posted" : "Line combinations for every team") + '</p></div><div class="pb"><h4>Lineups posted</h4>' + gameList(list) + "</div>";
    } else {
      var teams = isConf ? teamsOf(o.id, true) : teamsOf(o.id), act = teams.filter(function (k) { return !dis(k) && k !== "ushl_usntdp18"; }).length; /* U17 + U18 NTDP count as one USHL team */
      list = tonightFor(o, isConf);
      var lg = LOGO[logoKey(o)];
      html = '<div class="pm"><div class="pl">' + (lg ? '<img alt="' + esc(o.name) + '" src="' + lg + '">' : "") + "</div><h3>" + esc(o.name) + '</h3><p class="sub">' + esc(o.full || (isConf ? "NCAA Division I conference" : "")) + "</p>" +
        '<div class="st"><div><b>' + act + "</b><span>Teams</span></div><div><b>" + (gtN(o, isConf) != null ? gtN(o, isConf) : list.length) + "</b><span>Games " + TN() + "</span></div></div></div>" +
        '<div class="pb"><h4>' + TN() + '&rsquo;s lineups</h4>' + gameList(list) + "</div>" +
        (canEnter ? '<button type="button" class="go">Enter ' + esc(o.name) + " &rarr;</button>" : "");
    }
    panel.innerHTML = html;
    panel.style.setProperty("--hc", o ? o.col : "#ffcf6b");
    [].forEach.call(panel.querySelectorAll("li button"), function (b) { b.addEventListener("click", function () { openTeam(b.getAttribute("data-k")); }); });
    var go = panel.querySelector(".go"); if (go) go.addEventListener("click", function () { isConf ? pickConf(o) : pick(o); });
  }

  /* ---------- overlay items ---------- */
  function clearOv() { [].slice.call(ov.children).forEach(function (c) { if (c !== tip) c.remove(); }); lines.querySelector(".lead").innerHTML = ""; lines.querySelector(".arcs").innerHTML = ""; arcFor = null; tip.classList.remove("on"); }
  function addLabel(obj, conf, i) {
    var p = proj(obj.at[0], obj.at[1]), b;
    if (LK.badge) {
      var lg = LOGO[logoKey(obj)], bs = wide() ? (conf ? 54 : 64) : (conf ? 34 : 46);
      b = el("button", { type: "button", class: "lab b-" + LK.badge + (conf ? " cf" : ""), "data-id": obj.id, "data-n": obj.name, "data-x": p[0], "data-y": p[1], "aria-label": obj.name },
        '<span class="bd">' + (lg ? '<img alt="" src="' + lg + '">' : '<span class="tx">' + (obj.name === "Independent" ? "IND" : esc(obj.name)) + "</span>") + '</span><span class="bdn">' + esc(obj.name) + "</span>");
      b.style.setProperty("--bs", bs + "px"); b.style.setProperty("--dl", (i * 0.45) + "s");
      b.style.transform = "translate(-50%,-" + (bs / 2 + 6) + "px)";
    } else {
      b = el("button", { type: "button", class: "lab" + (conf ? " c" : ""), "data-id": obj.id, "data-n": obj.name, "data-x": p[0], "data-y": p[1] },
        '<span class="ring"></span><b>' + obj.name + "</b><small>" + (obj.full || (teamsOf(obj.id, true).length + " teams")) + "</small>");
    }
    b.style.setProperty("--hc", obj.col);
    b.addEventListener("mouseenter", function () { highlight(obj, conf); });
    b.addEventListener("mouseleave", function () { highlight(null); if (state.lv === 1) soft(state.lg.foot); });
    b.addEventListener("focus", function () { highlight(obj, conf); });
    b.addEventListener("click", function () { conf ? pickConf(obj) : pick(obj); });
    ov.appendChild(b);
  }
  function spread() {
    if (!LK.badge) return;
    var its = [].slice.call(ov.querySelectorAll(".lab")).map(function (b) { var s = scr(+b.getAttribute("data-x"), +b.getAttribute("data-y")); return { b: b, sx: s[0], sy: s[1], px: s[0], py: s[1], r: parseFloat(b.style.getPropertyValue("--bs")) || 50 }; });
    for (var it = 0; it < 150; it++) {
      for (var i = 0; i < its.length; i++) for (var j = i + 1; j < its.length; j++) {
        var a = its[i], c = its[j], dx = c.px - a.px, dy = c.py - a.py, d = Math.hypot(dx, dy), mn = (a.r + c.r) / 2 * (LK.badge === "tile" ? 1.6 : 1.3);
        if (d < mn) { if (d < 0.01) { dx = 1; dy = 0; d = 1; } var m = (mn - d) / 2 / d; a.px -= dx * m; a.py -= dy * m; c.px += dx * m; c.py += dy * m; }
      }
      its.forEach(function (n) { n.px += (n.sx - n.px) * 0.03; n.py += (n.sy - n.py) * 0.03; });
    }
    its.forEach(function (n) { n.b.setAttribute("data-dx", (n.px - n.sx).toFixed(1)); n.b.setAttribute("data-dy", (n.py - n.sy).toFixed(1)); });
  }
  function addDots(list) {
    list.forEach(function (k) {
      var p = proj(T[k][0], T[k][1]), l = L.filter(function (x) { return x.id === lgOf(k); })[0];
      var d = el("i", { class: "dot", "data-x": p[0], "data-y": p[1] });
      d.style.setProperty("--hc", l.col); d.style.setProperty("--dl", (Math.random() * 3).toFixed(2) + "s"); d.style.setProperty("--du", (2 + Math.random() * 2.5).toFixed(2) + "s");
      ov.appendChild(d);
    });
  }
  function setChips(list, conf) {
    chips.innerHTML = "";
    list.forEach(function (o) {
      var b = el("button", { type: "button", "data-n": o.name }, "<i></i>" + o.name); b.style.setProperty("--hc", o.col);
      b.addEventListener("mouseenter", function () { highlight(o, conf); });
      b.addEventListener("mouseleave", function () { highlight(null); if (state.lv === 1) soft(state.lg.foot); });
      b.addEventListener("click", function () { conf ? pickConf(o) : pick(o); });
      chips.appendChild(b);
    });
  }
  function soft(list) {
    var ps = landG.children;
    for (var i = 0; i < ps.length; i++) { var inl = list.indexOf(ps[i].getAttribute("data-r")) >= 0; ps[i].classList.remove("on"); ps[i].classList.toggle("soft", inl); ps[i].classList.toggle("dim", list.length > 0 && !inl); }
  }
  function setCrumb(t, sub) { crumb.innerHTML = t + (sub ? "<span>" + sub + "</span>" : ""); backBtn.style.display = state.lv > 0 ? "inline-block" : "none"; }

  /* ---------- levels ---------- */
  function showTop(ms) {
    state = { lv: 0, lg: null, cf: null };
    clearOv(); soft([]); highlight(null);
    setCrumb("", "");
    setChips(L, false); setPanel(null);
    setView(target(), ms, function () {
      addDots(Object.keys(T));
      L.forEach(function (l, i) { addLabel(l, false, i); });
      spread(); apply();
    });
  }
  /* World Juniors: the team closest to the visitor, from their time zone (no location prompt); Canada if unsure */
  function wjcHome() {
    var z = "";
    try { z = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (e) {}
    var M = { "Europe/Prague": "wjc_czechia", "Europe/Berlin": "wjc_germany", "Europe/Busingen": "wjc_germany", "Europe/Bratislava": "wjc_slovakia", "Europe/Stockholm": "wjc_sweden", "Europe/Zurich": "wjc_switzerland", "Europe/Helsinki": "wjc_finland", "Europe/Mariehamn": "wjc_finland", "Europe/Riga": "wjc_latvia", "Europe/Oslo": "wjc_norway" };
    if (M[z]) return M[z];
    if (/^Canada\//.test(z) || /^America\/(St_Johns|Halifax|Moncton|Glace_Bay|Goose_Bay|Toronto|Montreal|Nipigon|Thunder_Bay|Rainy_River|Atikokan|Iqaluit|Pangnirtung|Rankin_Inlet|Resolute|Coral_Harbour|Cambridge_Bay|Winnipeg|Regina|Swift_Current|Edmonton|Yellowknife|Inuvik|Vancouver|Dawson_Creek|Fort_Nelson|Creston|Whitehorse|Dawson|Blanc-Sablon)$/.test(z)) return "wjc_canada";
    if (/^US\//.test(z) || z === "Pacific/Honolulu" || /^America\/(New_York|Detroit|Chicago|Denver|Phoenix|Boise|Los_Angeles|Anchorage|Juneau|Sitka|Metlakatla|Yakutat|Nome|Adak|Menominee|Indiana\/.+|Kentucky\/.+|North_Dakota\/.+)$/.test(z)) return "wjc_usa";
    var lat = 45, lon = -(new Date().getTimezoneOffset()) / 4;
    if (TZLL[z]) { lat = TZLL[z][0]; lon = TZLL[z][1]; }
    var P = { wjc_canada: [45.4, -75.7], wjc_usa: [38.9, -77.0], wjc_czechia: [50.1, 14.4], wjc_germany: [52.5, 13.4], wjc_slovakia: [48.1, 17.1], wjc_sweden: [59.3, 18.1], wjc_switzerland: [46.9, 7.4], wjc_finland: [60.2, 24.9], wjc_latvia: [56.9, 24.1], wjc_norway: [59.9, 10.75] };
    var best = "wjc_canada", bd = 1e9, R = Math.PI / 180;
    Object.keys(P).forEach(function (k) {
      if (!T[k]) return;
      var a = P[k], d = Math.acos(Math.min(1, Math.sin(lat * R) * Math.sin(a[0] * R) + Math.cos(lat * R) * Math.cos(a[0] * R) * Math.cos((lon - a[1]) * R)));
      if (d < bd) { bd = d; best = k; }
    });
    return best;
  }
  function pick(l) {
    if (l.id === "WJC") { openTeam(wjcHome()); return; } /* World Juniors: go straight to the closest team's lineup */
    state = { lv: 1, lg: l, cf: null };
    clearOv(); highlight(null); soft(l.foot);
    setCrumb(l.name, l.full); setPanel(l, false, false);
    if (l.id === "NCAA") {
      setChips(CONF, true); setCrumb("NCAA", "Choose a conference");
      setView(target(), 900, function () { addDots(teamsOf("NCAA")); CONF.forEach(function (c, i) { addLabel(c, true, i); }); spread(); apply(); });
    } else {
      chips.innerHTML = "";
      setView(target(), 900, function () { addTeams(teamsOf(l.id)); });
    }
  }
  function pickConf(c) {
    state = { lv: 2, lg: L[4], cf: c };
    clearOv(); highlight(null); soft(c.foot);
    setCrumb(c.name, "NCAA Division I"); setPanel(c, true, false);
    chips.innerHTML = "";
    setView(target(), 900, function () { addTeams(teamsOf(c.id, true)); });
  }
  function goBack() { if (state.lv === 2) pick(L[4]); else showTop(900); }

  function logoSrc(k) { var s = (window.tsLG && window.tsLG[k]) || null; if (!s && typeof WJC_FLAG !== "undefined" && WJC_FLAG[k]) { var m = /src="([^"]+)"/.exec(WJC_FLAG[k]); s = m && m[1]; } return s; }
  function addTeams(ks) {
    var S = BW < 600 ? 34 : (BW < 900 ? 42 : 54);
    var R = visRect();
    var nodes = ks.map(function (k) { var p = proj(T[k][0], T[k][1]), s = scr(p[0], p[1]); return { k: k, x: p[0], y: p[1], sx: s[0], sy: s[1], px: s[0], py: s[1] }; });
    var min = S * 1.08;
    for (var it = 0; it < 220; it++) {
      for (var i = 0; i < nodes.length; i++) for (var j = i + 1; j < nodes.length; j++) {
        var a = nodes[i], b = nodes[j], dx = b.px - a.px, dy = b.py - a.py, d = Math.hypot(dx, dy);
        if (d < min) { if (d < 0.01) { dx = Math.cos(i + j); dy = Math.sin(i + j); d = 1; } var m = (min - d) / 2 / d; a.px -= dx * m; a.py -= dy * m; b.px += dx * m; b.py += dy * m; }
      }
      nodes.forEach(function (n) { n.px += (n.sx - n.px) * 0.02; n.py += (n.sy - n.py) * 0.02;
        n.px = Math.max(R[0] + S / 2, Math.min(R[2] - S / 2, n.px)); n.py = Math.max(R[1] - 10 + S / 2, Math.min(R[3] - S / 2, n.py)); });
    }
    var lead = lines.querySelector(".lead");
    nodes.forEach(function (n, i) {
      var off = dis(n.k), dx = n.px - n.sx, dy = n.py - n.sy;
      if (Math.hypot(dx, dy) > 8) {
        lead.appendChild(sel("line", { x1: n.sx, y1: n.sy, x2: n.px, y2: n.py, stroke: "rgba(200,225,245,.45)", "stroke-width": 1.2 }));
        lead.appendChild(sel("circle", { cx: n.sx, cy: n.sy, r: 2.6, fill: "#fff" }));
      }
      var src = logoSrc(n.k), col = (typeof C !== "undefined" && C[n.k]) ? C[n.k] : ["", "#334", "#334", "#fff"];
      var b = el("button", { type: "button", class: "tm" + (off ? " off" : ""), "data-x": n.x, "data-y": n.y, "data-dx": dx, "data-dy": dy, "aria-label": nm(n.k) + (off ? " (coming soon)" : "") },
        src ? '<img alt="" src="' + src + '">' : '<span class="ini" style="background:' + col[1] + ";color:" + col[3] + '">' + nm(n.k).replace(/[^A-Z]/g, "").slice(0, 3) + "</span>");
      b.style.setProperty("--s", S + "px");
      b.addEventListener("mouseenter", function () { tip.textContent = nm(n.k); tip.style.left = b.style.left; tip.style.top = (parseFloat(b.style.top) - S / 2) + "px"; tip.classList.add("on"); });
      b.addEventListener("mouseleave", function () { tip.classList.remove("on"); });
      if (!off) b.addEventListener("click", function () { openTeam(n.k); });
      ov.appendChild(b);
      setTimeout(function () { b.classList.add("in"); }, 20 + i * 18);
    });
    apply();
  }

  /* ---------- page integration ---------- */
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
    stopDrift();
    document.documentElement.classList.remove("maphome");
    root.style.display = "none";
    window.scrollTo(0, 0);
    if (skip) { try { history.pushState({ tsMap: 0 }, "", "/?lineups"); } catch (e) {} }
  }
  function show() {
    document.documentElement.classList.add("maphome");
    root.style.display = "";
    buildTonight();
    measure(); cur = null; showTop(0);
  }
  function addMapBtn() {
    var bar = document.querySelector("main .bar"); if (!bar || document.getElementById("mapBtn")) return;
    var b = el("button", { type: "button", id: "mapBtn" }, "Home");
    var sh = bar.querySelector("button"); if (sh) b.className = sh.className;
    b.style.cssText = "order:-1;margin-left:0;margin-right:4px";
    var sw = bar.querySelector(".shwrap"); if (sw && sw.parentNode) sw.parentNode.insertBefore(b, sw.nextSibling); else bar.appendChild(b);
    b.addEventListener("click", function () { try { history.pushState({ tsMap: 1 }, "", "/"); } catch (e) {} show(); window.scrollTo(0, 0); });
  }
  function isHome(q) { return location.pathname === "/" && !/[?&]team=/.test(q) && !/lineups/.test(q); }

  /* ---------- logo navigation for the lineup page ---------- */
  var NAV_CSS =
    "html.tsnav main .bar .sels>select{display:none!important}html.tsnav main .bar .sels{align-items:center;justify-content:center;flex:1 0 100%;width:100%!important;max-width:none!important}html.tsnav main .bar{justify-content:center}html.tsnav main .bar .gwrap{flex:1 0 100%!important;width:100%!important;max-width:none!important;margin-left:0!important;text-align:center!important}#tsTeams{flex:1 0 100%}" +
    ".tsnavw{position:relative;display:inline-flex;margin-right:4px}" +
    ".tsnavw .lgbtn{display:flex;align-items:center;gap:10px;height:48px;padding:4px 18px 4px 5px;border:1px solid #3a4a5c;border-radius:999px;background:#121a24;color:#e9f1f8;cursor:pointer;font:inherit;font-weight:700;font-size:15px}" +
    ".tsnavw .lgbtn:hover,.tsnavw .lgbtn[aria-expanded=true]{border-color:#6c86a3;background:#17222f}" +
    ".tsnavw .lt{display:flex;align-items:center;justify-content:center;background:#fff;border-radius:8px;overflow:hidden}" +
    ".tsnavw .lgbtn .lt{width:64px;height:38px;border-radius:999px}.tsnavw .lt img{max-width:84%;max-height:78%;display:block}.tsnavw .lt b{color:#0b1a2c;font-size:12px;font-weight:900;font-style:italic}" +
    ".tsnavw .cv{width:10px;height:10px;border-right:2px solid #9fb6ca;border-bottom:2px solid #9fb6ca;transform:rotate(45deg) translate(-2px,-2px);transition:transform .2s}" +
    ".tsnavw .lgbtn[aria-expanded=true] .cv{transform:rotate(225deg) translate(-2px,-2px)}" +
    ".tsnavw .lgdd{position:absolute;top:calc(100% + 8px);left:0;z-index:60;background:#0f1a27;border:1px solid #2c4258;border-radius:14px;padding:12px 12px 4px;box-shadow:0 14px 40px rgba(0,0,0,.65);width:max-content;max-width:min(92vw,520px)}" +
    ".tsnavw .lgdd[hidden]{display:none}" +
    ".tsnavw .lgdd h5{margin:2px 4px 8px;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#8fa6ba}" +
    ".tsnavw .lgdd .row{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px;justify-content:flex-start!important}#tsTeams{justify-content:center!important}" +
    ".tsnavw .lgdd button{display:flex;flex-direction:column;align-items:center;gap:6px;width:92px;padding:8px 4px;border:1px solid transparent;border-radius:10px;background:none;color:#cfe0ee;font:inherit;font-size:12px;font-weight:600;cursor:pointer}" +
    ".tsnavw .lgdd button:hover,.tsnavw .lgdd button.on{background:#17283a;border-color:#2f4a64}" +
    ".tsnavw .lgdd .lt{width:68px;height:42px}" +
    "#tsTeams{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 6px}" +
    "#tsTeams button{position:relative;width:46px;height:46px;padding:4px;border-radius:10px;border:1px solid transparent;background:rgba(255,255,255,.03);cursor:pointer;opacity:.72;transition:opacity .15s,transform .15s,background .15s}" +
    "#tsTeams button:hover,#tsTeams button:focus-visible{opacity:1;background:rgba(255,255,255,.09);transform:translateY(-2px);outline:none}" +
    "#tsTeams button.on{opacity:1;border-color:rgba(233,241,248,.85);background:rgba(255,255,255,.12);box-shadow:0 0 14px rgba(150,195,255,.35)}" +
    "#tsTeams button.off{cursor:default}#tsTeams button.off:hover,#tsTeams button.off:focus-visible{transform:none;opacity:.72;background:rgba(255,255,255,.03)}" +
    "#tsTeams img{width:100%;height:100%;object-fit:contain;display:block}#tsTeams img.flag{height:66%;margin:17% 0;object-fit:cover;border-radius:4px;box-shadow:0 0 0 1px rgba(255,255,255,.25)}" +
    "#tsTeams .ini{display:flex;width:100%;height:100%;align-items:center;justify-content:center;border-radius:50%;font-size:11px;font-weight:800;color:#fff;background:#2a3b4e}" +
    "#tsTeams .tt{position:absolute;left:50%;bottom:calc(100% + 6px);transform:translateX(-50%);white-space:nowrap;background:rgba(6,14,24,.95);border:1px solid #2c4760;border-radius:7px;padding:4px 8px;font-size:12px;font-weight:600;color:#e9f1f8;pointer-events:none;opacity:0;transition:opacity .12s;z-index:20}" +
    "#tsTeams button:hover .tt,#tsTeams button:focus-visible .tt{opacity:1}@media (hover:none){#tsTeams .tt{display:none}}" +
    "@media (max-width:600px){#tsTeams button{width:40px;height:40px}.tsnavw .lgdd button{width:76px}}";
  var NAV_LOGO = { __NCAA: "NCAA", OHL: "OHL", WHL: "WHL", QMJHL: "QMJHL", USHL: "USHL", PWHL: "PWHL", NCAA: "NCAA_B", NCAA_NCHC: "NCAA_NCHC", NCAA_HE: "NCAA_HE", NCAA_ECAC: "NCAA_ECAC", NCAA_CCHA: "NCAA_CCHA", NCAA_AHA: "NCAA_AHA", WJC: "WJC" };
  function navLabel(o) { return String(o.t || o.v).replace(/^NCAA - /, ""); }
  function navTile(v, label) {
    var src = NAV_LOGO[v] && LOGO[NAV_LOGO[v]];
    return '<span class="lt">' + (src ? '<img alt="" src="' + src + '">' : "<b>" + esc(v === "NCAA_IND" ? "IND" : v === "WJC" ? "WJC" : label) + "</b>") + "</span>";
  }
  function navInit() {
    var bar = document.querySelector("main .bar"), cat = document.getElementById("cat"), lg = document.getElementById("league"), tm = document.getElementById("team");
    if (!bar || !cat || !lg || !tm || document.getElementById("tsNav") || typeof LOPTS === "undefined") return;
    var st = el("style", { id: "tsNavCss" }); st.textContent = NAV_CSS; document.head.appendChild(st);
    // teams with no lineup yet still show their logo (greyed out and not clickable, like before)
    if (window.tsLG) ["ncaa_rit", "ncaa_merrimack", "ncaa_uconn", "ncaa_umasslowell"].forEach(function (k) { if (!window.tsLG[k]) window.tsLG[k] = "/teamlogos/" + k + ".png"; });
    document.documentElement.classList.add("tsnav");
    var nav = el("div", { id: "tsNav", class: "tsnavw" });
    var btn = el("button", { type: "button", class: "lgbtn", "aria-haspopup": "true", "aria-expanded": "false", "aria-label": "Change league" });
    var dd = el("div", { class: "lgdd", hidden: "" });
    nav.appendChild(btn); nav.appendChild(dd);
    var nav2 = el("div", { id: "tsNav2", class: "tsnavw" });
    var btn2 = el("button", { type: "button", class: "lgbtn", "aria-haspopup": "true", "aria-expanded": "false", "aria-label": "Change conference" });
    var dd2 = el("div", { class: "lgdd", hidden: "" });
    nav2.appendChild(btn2); nav2.appendChild(dd2);
    var sels = bar.querySelector(".sels") || bar; sels.insertBefore(nav, sels.firstChild); sels.insertBefore(nav2, nav.nextSibling);
    var strip = el("div", { id: "tsTeams", role: "list", "aria-label": "Teams" });
    var row = el("div", { id: "tsRow" }); row.appendChild(strip);
    var gw = bar.querySelector(".gwrap"); if (gw) bar.insertBefore(row, gw); else bar.parentNode.insertBefore(row, bar.nextSibling);
    var opts = LOPTS.filter(function (o) { return !o.d && o.v !== "NCAA_IP"; });
    var confs = opts.filter(function (o) { return /^NCAA/.test(o.v); });
    var leagues = opts.filter(function (o) { return !/^NCAA|^WJC/.test(o.v); });
    if (confs.length) leagues.push({ v: "__NCAA", t: "NCAA" });
    var groups = [["Leagues", leagues], ["Tournaments", opts.filter(function (o) { return /^WJC/.test(o.v); })]];
    function isNcaa(v) { return /^NCAA/.test(v); }
    function open(on) { dd.hidden = !on; btn.setAttribute("aria-expanded", on ? "true" : "false"); if (on) open2(false); }
    function open2(on) { dd2.hidden = !on; btn2.setAttribute("aria-expanded", on ? "true" : "false"); if (on) open(false); }
    btn.addEventListener("click", function (e) { e.stopPropagation(); open(dd.hidden); });
    btn2.addEventListener("click", function (e) { e.stopPropagation(); open2(dd2.hidden); });
    document.addEventListener("click", function (e) { if (!nav.contains(e.target)) open(false); if (!nav2.contains(e.target)) open2(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") { open(false); open2(false); } });
    function ddHtml(list, cur) {
      return '<div class="row">' + list.map(function (o) {
        var on = o.v === cur || (o.v === "__NCAA" && isNcaa(cur));
        return '<button type="button" data-v="' + esc(o.v) + '"' + (on ? ' class="on"' : "") + ">" + navTile(o.v, navLabel(o)) + "<span>" + esc(navLabel(o)) + "</span></button>";
      }).join("") + "</div>";
    }
    function render() {
      var cur = lg.value, curO = opts.filter(function (o) { return o.v === cur; })[0] || { v: cur, t: cur };
      var top = isNcaa(cur) ? { v: "__NCAA", t: "NCAA" } : curO;
      btn.innerHTML = navTile(top.v, navLabel(top)) + "<span>" + esc(navLabel(top)) + '</span><span class="cv"></span>';
      dd.innerHTML = groups.filter(function (g) { return g[1].length; }).map(function (g) { return "<h5>" + g[0] + "</h5>" + ddHtml(g[1], cur); }).join("");
      [].forEach.call(dd.querySelectorAll("button"), function (b) { b.addEventListener("click", function () {
        open(false); var v = b.getAttribute("data-v");
        if (v === "__NCAA") { if (!isNcaa(lg.value)) pickLeague(confs[0].v); setTimeout(function () { open2(true); }, 30); }
        else pickLeague(v);
      }); });
      nav2.style.display = isNcaa(cur) ? "" : "none";
      if (isNcaa(cur)) {
        btn2.innerHTML = navTile(cur, navLabel(curO)) + "<span>" + esc(navLabel(curO)) + '</span><span class="cv"></span>';
        dd2.innerHTML = "<h5>NCAA conferences</h5>" + ddHtml(confs, cur);
        [].forEach.call(dd2.querySelectorAll("button"), function (b) { b.addEventListener("click", function () { open2(false); pickLeague(b.getAttribute("data-v")); }); });
      }
      var teams = [].slice.call(tm.options).map(function (o) { return { k: o.value, n: o.textContent, off: o.disabled }; })
        .sort(function (a, b) { return a.n.localeCompare(b.n); });
      strip.innerHTML = teams.map(function (t) {
        var src = window.tsLG && window.tsLG[t.k], fl = false;
        if (!src && typeof WJC_FLAG !== "undefined" && WJC_FLAG[t.k]) { var fm = String(WJC_FLAG[t.k]).match(/src="([^"]+)"/); if (fm) { src = fm[1]; fl = true; } }
        return '<button type="button" role="listitem" data-k="' + esc(t.k) + '" class="' + (t.k === tm.value ? "on" : "") + (t.off ? " off" : "") + '" aria-label="' + esc(t.n) + (t.off ? " (coming soon)" : "") + '"' + (t.k === tm.value ? ' aria-current="true"' : "") + ">" +
          (src ? '<img alt="" src="' + src + '"' + (fl ? ' class="flag"' : "") + ">" : '<span class="ini">' + esc(t.n.replace(/[^A-Z]/g, "").slice(0, 3)) + "</span>") + '<span class="tt">' + esc(t.n) + "</span></button>";
      }).join("");
      [].forEach.call(strip.querySelectorAll("button"), function (b) {
        if (b.classList.contains("off")) return;
        b.addEventListener("click", function () { var k = b.getAttribute("data-k"); if (k === tm.value) return; tm.value = k; fire(tm); try { history.replaceState(history.state, "", "/?team=" + k); } catch (e) {} });
      });
    }
    function pickLeague(v) {
      if (v === lg.value) return;
      try { cat.value = typeof catOf === "function" ? catOf(v) : v; fire(cat); lg.value = v; fire(lg); } catch (e) {}
      try { history.replaceState(history.state, "", "/?team=" + tm.value); } catch (e) {}
      render();
    }
    var liveUpd = liveInit(row, strip, lg, tm, function (k) { var opt = [].filter.call(tm.options, function (x) { return x.value === k; })[0]; if (k === tm.value || !opt || opt.disabled) return; tm.value = k; fire(tm); try { history.replaceState(history.state, "", "/?team=" + k); } catch (e) {} render(); window.scrollTo({ top: 0, behavior: "smooth" }); });
    [cat, lg, tm].forEach(function (s) { s.addEventListener("change", function () { setTimeout(function () { render(); liveUpd(); boardFit(); }, 0); }); });
    window.addEventListener("resize", boardFit); setTimeout(boardFit, 800); boardFit();
    render(); liveUpd();
    cardInit(); hdrInit();
  }

  /* ---------- live scores panel beside the team logos ---------- */
  var LIVE_CSS =
    "#tsRow{flex:1 0 100%;display:flex;align-items:flex-start;gap:20px;width:100%;margin:10px 0 6px;box-sizing:border-box}" +
    "#tsRow #tsTeams{flex:1 1 auto;min-width:0;margin:0;justify-content:flex-start!important;align-content:flex-start}" +
    "#tsRow #tsTeams .tt{bottom:auto;top:calc(100% + 6px);z-index:30}#tsRow #tsTeams button:hover,#tsRow #tsTeams button:focus-visible{z-index:6}#tsRow #tsTeams button.ttl .tt{left:0;transform:none}#tsRow #tsTeams button.ttup .tt{top:auto;bottom:calc(100% + 6px)}" +   /* team-name tooltip below the logo so the header never covers it */
    "#tsLive{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;background:#0f1a27;border:1px solid #2c4258;border-radius:12px;overflow:hidden;text-align:left;color:#e9f1f8}" +
    "#tsLive[hidden]{display:none}" +
    "#tsLive .lvh{display:flex;align-items:baseline;justify-content:space-between;gap:8px;padding:9px 12px 7px;border-bottom:1px solid #22364a}" +
    "#tsLive .lvh b{font-size:13px;letter-spacing:.08em;text-transform:uppercase}#tsLive .lvh span{font-size:12px;color:#8fa6ba}" +
    "#tsLive .lvl{overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#3a4a5c transparent}" +
    "#tsLive .lvg{display:grid;grid-template-columns:1fr auto;align-items:center;gap:2px 10px;padding:7px 12px;border-bottom:1px solid rgba(255,255,255,.05)}#tsLive .lvg:last-child{border-bottom:0}" +
    // wide screens: logos in a 5-wide grid on the left, the scoreboard takes the rest and lays games out in columns
    "@media (min-width:901px){#tsRow #tsTeams{flex:0 0 auto;display:grid!important;grid-template-columns:repeat(var(--tc,10),46px);gap:6px}" +
    "#tsLive .lvl{display:grid;grid-auto-flow:column;grid-auto-columns:270px;overflow-x:auto;overflow-y:hidden}" +
    // only as wide as its games, kept on the right; once the games outgrow the space it stops at the logos and scrolls
    "#tsLive{flex:0 1 auto;margin-left:auto;min-width:300px}" +
    "#tsLive .lvg,#tsLive .lvg:last-child{border-bottom:1px solid rgba(255,255,255,.06);border-right:1px solid rgba(255,255,255,.06)}#tsLive .lve{grid-column:1/-1}}" +
    "#tsLive .lvt{display:flex;align-items:center;gap:8px;min-width:0;font-size:13px;color:#cfdbe6;grid-column:1}" +
    "#tsLive .lvt img,#tsLive .lvt .ini{width:22px;height:22px;flex:0 0 22px;object-fit:contain}#tsLive .lvt .ini{display:flex;align-items:center;justify-content:center;border-radius:50%;background:#2a3b4e;font-size:8px;font-weight:800;color:#fff}" +
    "#tsLive .lvt .n{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}#tsLive .lvt b{font-size:14px;min-width:16px;text-align:right;color:#e9f1f8}" +
    "#tsLive .lvt.w{color:#fff;font-weight:700}#tsLive .lvt.l{opacity:.7}" +
    "#tsLive .lvt[data-k]{cursor:pointer}#tsLive .lvt[data-k]:hover .n{text-decoration:underline}" +
    "#tsLive .lvs{grid-column:2;grid-row:1/span 2;text-align:right;font-size:12px;color:#9fb6ca;white-space:nowrap;line-height:1.35}" +
    "#tsLive .lvs .lv{display:inline-block;margin-top:2px;padding:1px 7px;border-radius:999px;background:#d7263d;color:#fff;font-size:10px;font-weight:800;letter-spacing:.06em}" +
    "#tsLive .lvs .fin{color:#e9f1f8;font-weight:700}" +
    "#tsLive .lve{padding:16px 12px;font-size:13px;color:#8fa6ba}" +
    "@media (max-width:900px){#tsRow{flex-direction:column;align-items:stretch}#tsRow #tsTeams{justify-content:center!important}#tsLive{flex:none;width:100%}}";
  function liveInit(row, strip, lg, tm, pick) {
    var st = el("style", { id: "tsLiveCss" }); st.textContent = LIVE_CSS; document.head.appendChild(st);
    var box = el("section", { id: "tsLive", "aria-label": "Scores" }); row.appendChild(box);
    var timer = 0, cur = "", seq = 0;
    function etDay(ms) { var p = {}; new Intl.DateTimeFormat("en-CA", { timeZone: "America/Toronto", year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(new Date(ms)).forEach(function (x) { p[x.type] = x.value; }); return p.year + "-" + p.month + "-" + p.day; }
    // the scoreboard day switches over at 10 am Eastern: before then it still shows the previous day's games
    function sbDay() { return etDay(Date.now() - 10 * 3600 * 1000); }
    function dayLabel(iso) { var d = new Date(iso + "T12:00:00"); return d.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric" }); }
    function hm(ms) { try { return new Date(ms).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", timeZoneName: "short" }); } catch (e) { return ""; } }
    function norm(s) { return String(s || "").toLowerCase().replace(/[^a-z]/g, ""); }
    function teamsNow() { return [].slice.call(tm.options).map(function (o) { return { k: o.value, n: o.textContent }; }); }
    function findKey(list, names) {
      var ns = names.map(norm).filter(Boolean);
      for (var i = 0; i < list.length; i++) if (ns.indexOf(norm(list[i].n)) >= 0) return list[i].k;
      for (i = 0; i < list.length; i++) { var n = norm(list[i].n); if (ns.some(function (x) { return x.length > 3 && (n.indexOf(x) >= 0 || x.indexOf(n) >= 0); })) return list[i].k; }
      return null;
    }
    function jsonp(url) {
      if (typeof window.scJsonp === "function") return window.scJsonp(url);
      return new Promise(function (res, rej) {
        var cb = "__tsl" + Date.now() + Math.floor(Math.random() * 1e6), s = document.createElement("script"), to;
        function done() { clearTimeout(to); try { delete window[cb]; } catch (e) { window[cb] = undefined; } s.remove(); }
        window[cb] = function (d) { done(); res(d); }; s.onerror = function () { done(); rej(new Error("load")); };
        to = setTimeout(function () { done(); rej(new Error("timeout")); }, 10000);
        s.src = url + "&callback=" + cb; document.head.appendChild(s);
      });
    }
    var HT = { OHL: ["ohl", "f1aa699db3d81487"], WHL: ["whl", "f1aa699db3d81487"], QMJHL: ["lhjmq", "f1aa699db3d81487"], USHL: ["ushl", "e828f89b243dc43f"], PWHL: ["pwhl", "446521baf8c38984"] };
    function ord(p) { return { 1: "1st", 2: "2nd", 3: "3rd" }[p] || p; }
    async function loadHT(code, day) {
      var d = await jsonp("https://lscluster.hockeytech.com/feed/index.php?feed=modulekit&view=scorebar&numberofdaysahead=2&numberofdaysback=1&key=" + code[1] + "&client_code=" + code[0] + "&lang=en&fmt=json");
      var list = ((d.SiteKit || d).Scorebar) || [], ts = teamsNow();
      return list.filter(function (x) { return x.Date === day; }).map(function (x) {
        var fin = x.GameStatus === "4" || /final/i.test(x.GameStatusString || ""), pre = x.GameStatus === "1" && !fin;
        var t0 = Date.parse(x.GameDateISO8601 || "") || 0, ps = x.PeriodNameShort, s;
        if (fin) s = { c: "F", t: "Final" + (ps === "OT" || ps === "SO" || /OT/.test(ps) ? "/" + ps : "") };
        else if (pre) s = { c: "P", t: t0 ? hm(t0) : (x.ScheduledFormattedTime || "") };
        else { var p = { 1: "1st", 2: "2nd", 3: "3rd", 4: "OT", 5: "SO" }[x.Period] || ps || "", c = String(x.GameClock || "").replace(/^0/, ""); s = { c: "L", t: x.Intermission === "1" ? "End " + p : p + (c && c !== "0:00" ? " · " + c : "") }; }
        function side(h) {
          var P = h ? "Home" : "Visitor", nm = String(x[P + "LongName"] || "").replace(/,/g, "");
          return { k: findKey(ts, [nm, x[P + "City"] + " " + x[P + "Nickname"]]), n: nm, logo: x[P + "Logo"], g: +x[P + "Goals"] || 0 };
        }
        return { t0: t0, s: s, a: side(false), h: side(true) };
      });
    }
    async function loadNC(day) {
      var j = await (await fetch("https://raw.githubusercontent.com/TopSixHockey/top-six-fantasy/live/ncaa_live.json?t=" + Date.now(), { cache: "no-store" })).json();
      var map = window.NCSEO || {}, rev = {}, mine = {};
      /* logos for NCAA teams the site knows but has no lineup page for (NCAA.com id -> team key): logo instead of initials */
      var XSEO = { uconn: "ncaa_uconn", merrimack: "ncaa_merrimack", "umass-lowell": "ncaa_umasslowell", "rochester-inst": "ncaa_rit", colgate: "ncaa_colgate", maryville: "ncaa_maryville" };
      Object.keys(map).forEach(function (k) { rev[map[k]] = k; });
      teamsNow().forEach(function (t) { if (map[t.k]) mine[map[t.k]] = 1; });
      return (j.games || []).filter(function (g) { return g.date === day && (g.teams || []).some(function (t) { return mine[t.seo]; }); }).map(function (g) {
        var per = String(g.period || ""), s;
        if (g.state === "F") { var o = /(\d?OT|SO)/i.exec(per); s = { c: "F", t: "Final" + (o ? "/" + o[1].toUpperCase() : "") }; }
        else if (g.state === "P" || !g.state) s = { c: "P", t: g.start ? hm(g.start * 1000) : "" };
        else { per = per.replace(/^(\d)(ST|ND|RD|TH)\b/i, function (_, n, x) { return n + x.toLowerCase(); }); var ck = String(g.clock || "").replace(/^0/, ""); s = { c: "L", t: per + (ck ? " · " + ck : "") }; }
        function side(h) { var t = (g.teams || []).filter(function (x) { return !!x.home === h; })[0] || {}; var k = rev[t.seo] || null, xk = !k && XSEO[t.seo]; return { k: k, n: t.name || "", logo: (xk && window.tsLG && window.tsLG[xk]) || null, g: +t.score || 0 }; }
        return { t0: (g.start || 0) * 1000, s: s, a: side(false), h: side(true) };
      });
    }
    /* World Juniors 2027 (Edmonton & Red Deer): schedule in Eastern Time (IIHF, Sept 22, 2026); playoff matchups are filled in once they're set */
    var WJ_T = WJD().T, WJ_S = WJD().S;
    function wjSide(c, rnd) {
      var t = WJ_T[c]; if (!t) return { k: null, n: rnd || "TBD", logo: null, g: 0 };
      var src = t[2] || null; if (!src && typeof WJC_FLAG !== "undefined" && WJC_FLAG[t[0]]) { var fm = String(WJC_FLAG[t[0]]).match(/src="([^"]+)"/); if (fm) src = fm[1]; }
      return { k: t[0], n: t[1], logo: src, g: 0 };
    }
    function wjGames(day) {
      return WJ_S.filter(function (x) { return x[0] === day; }).map(function (x) {
        var t0 = Date.parse(x[0] + "T" + x[1] + ":00-05:00") || 0;
        return { t0: t0, s: { c: "P", t: hm(t0) }, a: wjSide(x[2], x[4] ? x[4] : ""), h: wjSide(x[3], x[4] ? "TBD" : "") };
      });
    }
    // live scores from the IIHF feed (copied to the live-wjc branch by "World Juniors live scores"); null if it can't be read
    async function loadWJ() {
      try {
        var j = await (await fetch("https://raw.githubusercontent.com/TopSixHockey/top-six-fantasy/live-wjc/wjc_live.json?t=" + Date.now(), { cache: "no-store" })).json();
        window.tsWJL = j.games || []; if (window.tsCardSync) try { window.tsCardSync(); } catch (e) {}
        /* tournament stats for the stat pop-ups (index.html popWjc), by team key and sweater number */
        try { var WT = WJD().T, WS = { s: {}, g: {} }; ["ps", "gs"].forEach(function (f) { var o = j[f] || {}; for (var c in o) if (WT[c]) WS[f === "ps" ? "s" : "g"][WT[c][0]] = o[c]; }); window.tsWJS = WS; } catch (e) {}
        return (j.games || []).map(function (x) {
          var t0 = Date.parse(x.d) || 0, s, tx = String(x.tx || "");
          if (x.st === "scheduled") s = { c: "P", t: hm(t0) };
          else if (x.st === "inPlay") {
            var m = /period\s*(\d)/i.exec(tx), p = m ? ({ 1: "1st", 2: "2nd", 3: "3rd" }[m[1]] || "OT") : /shoot/i.test(tx) ? "SO" : /overtime|^ot/i.test(tx) ? "OT" : tx;
            var pe = /period\s*(\d)\s*ended/i.exec(tx);
            s = { c: "L", t: pe ? "End " + ({ 1: "1st", 2: "2nd", 3: "3rd" }[pe[1]] || "OT") : /interm|break|end of/i.test(tx) ? tx.replace(/^(\d)\w*\s*intermission$/i, function (_, n) { return "End " + ({ 1: "1st", 2: "2nd", 3: "3rd" }[n] || n); }) : p };
            if (x.clk) s.t = String(x.clk).replace(/^(\S+)\s+(\d+:\d\d)$/, "$1 · $2");   // TSN's game clock (e.g. "1st 12:34")
          } else s = { c: "F", t: "Final" + (x.so ? "/SO" : x.ot ? "/OT" : "") };
          var a = wjSide(x.h, x.stage || ""), h = wjSide(x.g, x.stage ? "TBD" : "");
          a.g = +x.hs || 0; h.g = +x.gs || 0;
          return { day: etDay(t0), t0: t0, s: s, a: a, h: h };
        });
      } catch (e) { return null; }
    }
    // today's games; on a day without any, the next day that has games
    function wjNext(day) {
      var g = wjGames(day); if (g.length) return [day, g];
      for (var i = 0; i < WJ_S.length; i++) if (WJ_S[i][0] > day) return [WJ_S[i][0], wjGames(WJ_S[i][0])];
      return [day, []];
    }
    function teamHtml(t, o, fin) {
      var src = (t.k && window.tsLG && window.tsLG[t.k]) || t.logo, cls = fin ? (t.g > o.g ? " w" : " l") : "";
      return '<div class="lvt' + cls + '"' + (t.k ? ' data-k="' + esc(t.k) + '"' : "") + ">" + (src ? '<img alt="" src="' + esc(src) + '">' : '<span class="ini">' + esc(String(t.n).replace(/[^A-Z]/g, "").slice(0, 3)) + "</span>") +
        '<span class="n">' + esc(t.n) + "</span>" + (fin || cls !== "" || o.__live ? "<b>" + t.g + "</b>" : "") + "</div>";
    }
    function paint(day, games, lab) {
      games.sort(function (a, b) { return (a.s.c === "L" ? 0 : 1) - (b.s.c === "L" ? 0 : 1) || a.t0 - b.t0; });
      var live = games.some(function (g) { return g.s.c === "L"; });
      // "Today's games" from the 10 am switch-over until the first puck drop, then "Scores" until 10 am the next day
      var started = games.some(function (g) { return g.s.c !== "P"; });
      var html = '<div class="lvh"><b>' + (lab || (started ? "Scores" : TN() + "&rsquo;s games")) + "</b><span>" + esc(dayLabel(day)) + "</span></div>";
      html += '<div class="lvl">' + (games.length ? games.map(function (g) {
        var fin = g.s.c === "F", lv = g.s.c === "L", show = fin || lv;
        var A = g.a, H = g.h; A.__live = H.__live = show;
        var stat = fin ? '<span class="fin">' + esc(g.s.t) + "</span>" : lv ? esc(g.s.t) + '<br><span class="lv">LIVE</span>' : esc(g.s.t);
        return '<div class="lvg">' + teamHtml(A, H, fin) + teamHtml(H, A, fin) + '<div class="lvs">' + stat + "</div></div>";
      }).join("") : '<div class="lve">No games ' + (day === etDay(Date.now()) ? TN().toLowerCase() : "on " + esc(dayLabel(day))) + ".</div>") + "</div>";
      box.innerHTML = html;
      [].forEach.call(box.querySelectorAll(".lvt[data-k]"), function (n) { n.addEventListener("click", function () { pick(n.getAttribute("data-k")); }); });
      fitH();
      if (live) return 30000;
      var soon = games.some(function (g) { return g.s.c === "P" && g.t0 && g.t0 - Date.now() < 30 * 60000; });
      return soon ? 60000 : 300000;
    }
    function place() {
      // stretch the logos + scores row across the whole dark band, lined up with the header's logo (24px in from the edge)
      var wide = window.matchMedia && matchMedia("(min-width:901px)").matches;
      row.style.marginLeft = ""; row.style.width = "";
      if (!wide || box.hidden) return;
      var cw = document.documentElement.clientWidth, left = row.getBoundingClientRect().left;
      row.style.marginLeft = Math.round(24 - left) + "px"; row.style.width = (cw - 48) + "px";
    }
    function fitH() {
      place();
      var l = box.querySelector(".lvl"); if (!l) return;
      var wide = window.matchMedia && matchMedia("(min-width:901px)").matches;
      // wide: logos in two rows; the games sit in one row that scrolls sideways when there are more than fit
      strip.style.setProperty("--tc", Math.max(1, Math.ceil(strip.children.length / 2)));
      // names under the logos in the first column start at the logo instead of centring, so they never run off the left edge
      // and names for the bottom row go above the logo, so the photo below never covers them
      var top0 = strip.children[0] ? strip.children[0].offsetTop : 0;
      [].forEach.call(strip.children, function (b) { b.classList.toggle("ttl", wide && b.offsetLeft - strip.offsetLeft < 60); b.classList.toggle("ttup", wide && b.offsetTop > top0 + 4); });
      l.style.maxHeight = wide ? "" : "260px";
      if (!l.__wh) { l.__wh = 1; l.addEventListener("wheel", function (e) { if (l.scrollWidth > l.clientWidth + 2 && Math.abs(e.deltaY) > Math.abs(e.deltaX)) { l.scrollLeft += e.deltaY; e.preventDefault(); } }, { passive: false }); }
    }
    async function tick(force) {
      clearTimeout(timer);
      var v = lg.value, my = ++seq, day = sbDay();
      var code = HT[v], nc = /^NCAA/.test(v), wj = v === "WJC";
      if (!code && !nc && !wj) { box.hidden = true; place(); return; }
      box.hidden = false;
      if (force || v !== cur) { cur = v; box.innerHTML = '<div class="lvh"><b>Scores</b><span>' + esc(dayLabel(day)) + '</span></div><div class="lve">Loading&hellip;</div>'; }
      if (document.hidden && !force) { timer = setTimeout(tick, 15000); return; }
      var next = 120000;
      // before 10 am the box keeps the previous day's scores, but if there were no games that day it moves to today right away
      var today = etDay(Date.now());
      try { if (wj) {
        var lv = await loadWJ(); if (my !== seq) return;
        if (lv && lv.length) {
          var on = function (d) { return lv.filter(function (g) { return g.day === d; }); };
          if (day !== today && !on(day).length) day = today;
          var wg = on(day), wday = day;
          if (!wg.length) { var nx = lv.filter(function (g) { return g.day > day; }).sort(function (x, y) { return x.t0 - y.t0; })[0]; if (nx) { wday = nx.day; wg = on(wday); } }
          next = paint(wday, wg, wday === day ? "" : "Next games"); if (next) next = Math.min(next, 600000);
        } else { if (day !== today && !wjGames(day).length) day = today; var wd = wjNext(day); next = paint(wd[0], wd[1], wd[0] === day ? "" : "Next games"); if (next) next = Math.min(next, 600000); }
      } else { var games = code ? await loadHT(code, day) : await loadNC(day); if (my !== seq) return; if (!games.length && day !== today) { day = today; games = code ? await loadHT(code, day) : await loadNC(day); if (my !== seq) return; } next = paint(day, games); } }
      catch (e) { if (my !== seq) return; if (!box.querySelector(".lvg")) box.innerHTML = '<div class="lvh"><b>Scores</b><span>' + esc(dayLabel(day)) + '</span></div><div class="lve">Scores aren&rsquo;t available right now.</div>'; }
      timer = setTimeout(tick, next);
    }
    window.addEventListener("resize", fitH);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) tick(); });
    var last = "";
    return function () { if (lg.value !== last) { last = lg.value; tick(true); } else fitH(); };
  }

  /* team logo (or flag) beside the message board heading; added once the logos have loaded, and again whenever the board redraws */
  (function () {
    function fix() {
      var b = document.getElementById("board"), h2 = b && b.querySelector("h2"); if (!h2 || typeof BD === "undefined" || !BD) return;
      var ex = h2.querySelector(".bd-logo"); if (ex) { outl(ex); return; }
      var k = BD.key, s = window.tsLG && window.tsLG[k];
      if (!s && typeof WJC_FLAG !== "undefined" && WJC_FLAG[k]) { var m = String(WJC_FLAG[k]).match(/src="([^"]+)"/); if (m) s = m[1]; }
      if (!s) { var t = document.getElementById("teamLogo"); if (t && t.getAttribute("src") && typeof curKey !== "undefined" && curKey === k) s = t.getAttribute("src"); }
      if (!s) return;
      var im = document.createElement("img"); im.className = "bd-logo"; im.alt = ""; im.src = s; im.style.cssText = (/^wjc_/.test(k) ? "border:1.5px solid #fff;border-radius:3px;" : "") + "height:36px;width:auto;max-width:60px;object-fit:contain;flex:none";
      h2.style.display = "flex"; h2.style.alignItems = "center"; h2.style.gap = "12px"; h2.insertBefore(im, h2.firstChild); outl(im);
    }
    // logos that blend into their board colour get a thin white outline
    var BD_OUT = { ncaa_bostonuniversity: 1, peterborough: 1 };
    function outl(im) { var f = BD_OUT[BD.key] ? "drop-shadow(1px 0 0 #fff) drop-shadow(-1px 0 0 #fff) drop-shadow(0 1px 0 #fff) drop-shadow(0 -1px 0 #fff)" : ""; if (im.style.filter !== f) im.style.filter = f; }
    function start() { var b = document.getElementById("board"); if (!b) { setTimeout(start, 500); return; } new MutationObserver(fix).observe(b, { childList: true, subtree: true }); fix(); setTimeout(fix, 1500); setTimeout(fix, 4000); }
    start();
  })();
  /* message board: stretched almost edge to edge on wide screens (24px in from each side, like the header) */
  function boardFit() {
    var b = document.getElementById("board"); if (!b) return;
    b.style.marginLeft = ""; b.style.width = ""; b.style.maxWidth = "";
    if (!(window.matchMedia && matchMedia("(min-width:901px)").matches) || !b.offsetWidth) return;
    var cw = document.documentElement.clientWidth, l = b.getBoundingClientRect().left;
    b.style.boxSizing = "border-box"; b.style.maxWidth = "none";
    b.style.marginLeft = Math.round(24 - l) + "px"; b.style.width = (cw - 48) + "px";
  }

  /* ---------- team info card on the arena photo ---------- */
  var CARD_CSS =
    "html.tscard .rink>#teamLogo,html.tscard .rink>button[id$=Tab],html.tscard #rankBadge{visibility:hidden!important;pointer-events:none!important}" +
    "html.tscard main .bar .gwrap{display:none!important}" +
    "#tsCard{position:absolute;top:12px;left:12px;z-index:5;background:rgba(11,29,58,.96);color:#e9f1f8;border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:12px 14px;box-shadow:0 8px 24px rgba(0,0,0,.45);max-width:min(380px,calc(100% - 24px));text-align:left}" +
    "#tsCard .tctop{display:flex;gap:12px;align-items:center}" +
    "html.tscard main{padding-bottom:0!important}html.tscard #contactUs{margin-top:16px!important}" +
    "#tsCard .tcrec{font-size:14px;color:#fff;margin:0 0 6px;font-weight:600}#tsCard .tcrec span{color:#a9b8c8;font-weight:400}#tsCard .tcrec b{font-weight:800}" +
    "@media (min-width:601px){#tsCard{transform:scale(1.2);transform-origin:top left}}" +
    /* preview (?card=center): the card centred over the lineup, lined up with the Forwards bar */
    "html.tscardc #tsCard{left:50%!important;transform:translateX(-50%);box-sizing:border-box;max-width:none}html.tscardc #tsCard .tctop,html.tscardc #tsCard .tcbtns{justify-content:center}html.tscardc #tsCard .tclogo{position:absolute;margin:0}" +
    /* layout options for the centred card (?cardv=1..4): every line of text starts at the same left edge, the block sits centred */
    "html.tscardc.tscv #tsCard .tctxt,html.tscardc.tscv #tsCard .tcrec,html.tscardc.tscv #tsCard .game,html.tscardc.tscv #tsCard .score{text-align:left!important}" +
    "html.tscardc.tscv #tsCard .tctxt .tcbtns{justify-content:flex-start;margin-top:10px}" +
    "html.tscardc.tscv2 #tsCard .tctxt{border-left:2px solid rgba(255,255,255,.16);padding-left:20px}html.tscardc.tscv2 #tsCard .tcrec{font-size:15px}" +
    "html.tscardc.tscv3 #tsCard .tclogo{width:94px;height:94px}html.tscardc.tscv3 #tsCard .score{font-size:19px}html.tscardc.tscv3 #tsCard .tcrec{font-size:15px}" +
    "html.tscardc.tscv4 #tsCard .tctxt{display:flex;flex-direction:column}html.tscardc.tscv4 #tsCard .score{order:-1;font-size:19px;margin:0 0 6px}html.tscardc.tscv4 #tsCard .game{order:0;margin:0}html.tscardc.tscv4 #tsCard .tcrec{order:1;margin:2px 0 0;font-size:13px}html.tscardc.tscv4 #tsCard .tctxt .tcbtns{order:2}html.tscardc #tsCard .tctxt,html.tscardc #tsCard .tcrec,html.tscardc #tsCard .game,html.tscardc #tsCard .score{text-align:center!important}@media (min-width:601px){html.tscardc #tsCard{transform:translateX(-50%) scale(1.2);transform-origin:top center}}" +
    "#tsCard .tclogo{width:72px;height:72px;object-fit:contain;flex:0 0 72px;filter:drop-shadow(0 2px 4px rgba(0,0,0,.45))}" +
    "#tsCard .game{font-size:13px;color:#a9b8c8;margin:0 0 4px;text-align:left}#tsCard .game b{color:#fff}" +
    "#tsCard .score{font-size:13px;font-weight:700;margin:0;text-align:left;color:#fff!important;white-space:nowrap}#tsCard .score .st{font-size:10.5px}#tsCard .tctxt{min-width:0}#tsCard .score .w{color:#fff!important}#tsCard .game{color:#a9b8c8!important}" +
    "#tsCard .tcrank{display:inline-flex;align-items:center;gap:6px;margin-top:10px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.14);border-radius:999px;padding:4px 10px;font-size:12px;font-weight:700}#tsCard .tcrank img{height:14px;width:auto}" +
    "#tsCard .tcbtns{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:10px}#tsCard .tcbtns .tcrank{margin-top:0}" +
    "#tsCard .tcrank .t{color:#fff}#tsCard .tcrank .n{color:#ff9a1f;font-size:14px;font-weight:800;line-height:1}#tsCard .tcrank img.lg{filter:drop-shadow(1px 0 0 #fff) drop-shadow(-1px 0 0 #fff) drop-shadow(0 1px 0 #fff) drop-shadow(0 -1px 0 #fff)}#tsCard .tcrank img.lg2{height:9px}" +
    "#tsCard .tcbtns button{background:rgba(255,255,255,.08);color:#fff;border:1px solid rgba(255,255,255,.4);border-radius:999px;padding:6px 12px;font:inherit;font-weight:700;font-size:12px;line-height:1;cursor:pointer}#tsCard .tcbtns button:hover{background:rgba(255,255,255,.18)}" +
    "@media (max-width:600px){#tsCard{padding:8px 10px}#tsCard .tctop{gap:9px}#tsCard .tclogo{width:50px;height:50px;flex-basis:50px}#tsCard .game{font-size:11.5px}#tsCard .score{font-size:13px}#tsCard .tcbtns{margin-top:8px}#tsCard .tcbtns button{padding:5px 10px;font-size:11px}}";
  /* ---------- league / share / map row up in the header (wide desktop) ---------- */
  function hdrInit() {
    var sels = document.querySelector("main .bar .sels"), hd = document.querySelector("header"), wrap = hd && hd.querySelector(".wrap.brand");
    if (!sels || !wrap || document.getElementById("tsHdrCss")) return;
    var st = el("style", { id: "tsHdrCss" });
    st.textContent = "header.tshdrOn{position:relative;z-index:40}" +
      "header .sels.tshdr{position:absolute!important;top:50%;transform:translateY(-50%);margin:0!important;width:auto!important;max-width:none!important;flex-wrap:nowrap!important;justify-content:flex-start!important;align-items:center!important;z-index:41}header .sels.tshdr>select,header .sels.tshdr2>select{display:none!important}" +
      "header .sels.tshdr2{position:static!important;display:flex!important;flex-wrap:wrap!important;justify-content:center!important;align-items:center!important;width:100%!important;max-width:none!important;margin:0!important;padding:2px 12px 14px!important;box-sizing:border-box}";
    document.head.appendChild(st);
    var home = sels.parentNode, mark = document.createComment("sels"); home.insertBefore(mark, sels);
    function back() { if (sels.parentNode !== home) { home.insertBefore(sels, mark.nextSibling); } sels.classList.remove("tshdr", "tshdr2"); sels.style.left = ""; hd.classList.remove("tshdrOn"); }
    function below() { sels.classList.remove("tshdr"); sels.classList.add("tshdr2"); sels.style.left = ""; }
    function fit() {
      var de = document.documentElement;
      if (de.classList.contains("maphome") || !(window.matchMedia && matchMedia("(min-width:600px)").matches)) return back();
      if (sels.parentNode !== hd) hd.appendChild(sels);
      hd.classList.add("tshdrOn");
      if (!(window.matchMedia && matchMedia("(min-width:900px)").matches)) return below();
      sels.classList.remove("tshdr2"); sels.classList.add("tshdr");
      var hb = hd.getBoundingClientRect(), w = sels.offsetWidth;
      var txt = wrap.querySelector(":scope>div:not(.hdrR)"), r = wrap.querySelector(".hdrR");
      var lo = (txt ? txt.getBoundingClientRect().right : hb.left) - hb.left + 24;
      var hi = (r ? r.getBoundingClientRect().left : hb.right) - hb.left - 24;
      if (hi - lo < w) return below();
      var x = Math.min(Math.max(hb.width / 2 - w / 2, lo), hi - w);
      sels.style.left = Math.round(x) + "px";
    }
    window.addEventListener("resize", fit);
    if (window.ResizeObserver) { var ro = new ResizeObserver(function () { fit(); }); ["tsNav", "tsNav2"].forEach(function (id) { var n = document.getElementById(id); if (n) ro.observe(n); }); }
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
    fit(); setTimeout(fit, 600);
  }

  /* World Juniors 2027: teams, groups and schedule (Eastern Time; IIHF, Sept 22, 2026). A result goes in as [..., visitorGoals, homeGoals, "OT"/"SO"] */
  function WJD() {
    return WJD.d || (WJD.d = {
      T: { CAN: ["wjc_canada", "Canada"], CZE: ["wjc_czechia", "Czechia"], FIN: ["wjc_finland", "Finland"], GER: ["wjc_germany", "Germany"], LAT: ["wjc_latvia", "Latvia"], SVK: ["wjc_slovakia", "Slovakia"], SWE: ["wjc_sweden", "Sweden"], SUI: ["wjc_switzerland", "Switzerland"], USA: ["wjc_usa", "United States"], NOR: ["wjc_norway", "Norway"] },
      R: { SWE: 1, CZE: 2, CAN: 3, FIN: 4, USA: 5, SUI: 6, LAT: 7, SVK: 8, GER: 9 },   // 2026 World Juniors final placing (Norway was promoted from Division I)
      P: { NOR: "Promoted" },   // 2026 result for teams that did not play the top division
      G: { FIN: "Group A", GER: "Group A", SVK: "Group A", SWE: "Group A", USA: "Group A", CAN: "Group B", CZE: "Group B", LAT: "Group B", NOR: "Group B", SUI: "Group B" },
      S: [["2026-12-26","13:00","CZE","NOR"],["2026-12-26","15:30","SWE","FIN"],["2026-12-26","18:00","CAN","SUI"],["2026-12-26","20:30","USA","GER"],["2026-12-27","13:00","LAT","CZE"],["2026-12-27","15:30","SVK","SWE"],["2026-12-27","18:00","SUI","NOR"],["2026-12-27","20:30","GER","FIN"],["2026-12-28","15:30","SVK","USA"],["2026-12-28","18:00","CAN","LAT"],["2026-12-29","13:00","SUI","CZE"],["2026-12-29","15:30","FIN","USA"],["2026-12-29","18:00","NOR","CAN"],["2026-12-29","20:30","SWE","GER"],["2026-12-30","14:00","NOR","LAT"],["2026-12-30","17:30","GER","SVK"],["2026-12-31","13:00","LAT","SUI"],["2026-12-31","15:30","FIN","SVK"],["2026-12-31","18:00","CZE","CAN"],["2026-12-31","20:30","USA","SWE"],["2027-01-02","13:00","","","Quarterfinal 1"],["2027-01-02","15:30","","","Quarterfinal 2"],["2027-01-02","18:00","","","Quarterfinal 3"],["2027-01-02","20:30","","","Quarterfinal 4"],["2027-01-04","16:30","","","Semifinal 1"],["2027-01-04","20:30","","","Semifinal 2"],["2027-01-05","16:30","","","Bronze medal game"],["2027-01-05","20:30","","","Gold medal game"]]
    });
  }
  /* World Juniors team card: flag, tournament record (group) and next game */
  function wjCard(k) {
    var D = WJD(), code = null; Object.keys(D.T).forEach(function (c) { if (D.T[c][0] === k) code = c; }); if (!code) return null;
    var src = null; if (typeof WJC_FLAG !== "undefined" && WJC_FLAG[k]) { var fm = String(WJC_FLAG[k]).match(/src="([^"]+)"/); if (fm) src = fm[1]; }
    var w = 0, l = 0, o = 0, nx = null, now = Date.now();
    D.S.forEach(function (x) {
      if (x[2] !== code && x[3] !== code) return;
      var t0 = Date.parse(x[0] + "T" + x[1] + ":00-05:00") || 0, me = x[2] === code ? 5 : 6, them = me === 5 ? 6 : 5;
      if (x[5] != null && x[6] != null) { if (+x[me] > +x[them]) w++; else if (x[7]) o++; else l++; }
      else if (!nx && t0 > now - 3 * 3600000) nx = [x, t0];
    });
    /* live data (IIHF feed, loaded by the scores box): record from finished games, the score of a game on now or
       finished today, and the next game */
    var LV = (window.tsWJL || []).filter(function (x) { return x.h === code || x.g === code; }), sc = "", lg = "";
    if (LV.length) {
      w = 0; l = 0; o = 0; nx = null;
      var etd = function (ms) { try { return new Date(ms).toLocaleDateString("en-CA", { timeZone: "America/Toronto" }); } catch (e) { return ""; } }, today = etd(now);
      LV.sort(function (a, b) { return (Date.parse(a.d) || 0) - (Date.parse(b.d) || 0); }).forEach(function (x) {
        var t0 = Date.parse(x.d) || 0, home = x.h === code, mg = +(home ? x.hs : x.gs) || 0, og = +(home ? x.gs : x.hs) || 0, opT = D.T[home ? x.g : x.h], opn = opT ? opT[1] : (home ? x.g : x.h);
        var fin = x.st !== "scheduled" && x.st !== "inPlay";
        if (fin) { if (mg > og) w++; else if (x.ot || x.so) o++; else l++; }
        if (x.st === "scheduled") { if (!nx) nx = [[x.d.slice(0, 10), "", x.h, x.g], t0]; return; }
        if (x.st !== "inPlay" && etd(t0) !== today && !fin) return;
        var nm = function (n, a, b) { return fin && a > b ? '<span class="w">' + esc(n) + " " + a + "</span>" : esc(n) + " " + a; };
        var line = nm(D.T[code][1], mg, og) + " &ndash; " + nm(opn, og, mg);
        if (fin) {   // the latest finished game, shown as "Last game" like the other leagues
          var ld = ""; try { ld = new Date(t0).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "America/Toronto" }); } catch (e) {}
          lg = '<div class="game">Last game: <b>vs ' + esc(opn) + "</b>" + (ld ? " &middot; " + esc(ld) : "") + "</div>";
          sc = line + '<span class="sg"> </span><span class="st">Final' + (x.so ? "/SO" : x.ot ? "/OT" : "") + "</span>";
        }
        else {
          var tx = String(x.tx || ""), pm = /period\s*(\d)/i.exec(tx), im = /^(\d)\w*\s*intermission/i.exec(tx) || /period\s*(\d)\s*ended/i.exec(tx);
          var per = im ? "End " + ({ 1: "1st", 2: "2nd", 3: "3rd" }[im[1]] || im[1]) : pm ? ({ 1: "1st", 2: "2nd", 3: "3rd" }[pm[1]] || "OT") : /shoot/i.test(tx) ? "SO" : /overtime/i.test(tx) ? "OT" : tx;
          if (x.clk) per = String(x.clk).replace(/^(\S+)\s+(\d+:\d\d)$/, "$1 · $2");   // TSN's game clock
          sc = line + (per ? '<span class="clk">' + esc(per) + "</span>" : "") + '<span class="sg"> </span><span class="st live">Live</span>';
        }
      });
    }
    var txt = '<div class="tcrec"><span>Record:</span> <b>' + w + "-" + l + "-" + o + "</b> (" + esc(D.G[code] || "") + ")</div>";
    var pr = D.R[code];
    if (pr) {
      var MC = { 1: ["#f5c542", "#b8860b"], 2: ["#d9dde3", "#8a929c"], 3: ["#d08a4e", "#8b5a2b"] }[pr], ord = pr + ([, "st", "nd", "rd"][pr] || "th");
      var md = MC ? ' <svg class="wjmd" width="15" height="19" viewBox="0 0 15 19" aria-label="' + ["", "Gold", "Silver", "Bronze"][pr] + ' medal" style="vertical-align:-3px;margin-left:3px"><path d="M2 0h4l2.5 6.5L11 0h2l-3.5 8.5h-5z" fill="#c8102e"/><path d="M6 0h3l-1.5 4z" fill="#1f4fa8"/><circle cx="7.5" cy="12.5" r="5.6" fill="' + MC[0] + '" stroke="' + MC[1] + '" stroke-width="1.3"/><text x="7.5" y="15.3" text-anchor="middle" font-size="7.5" font-weight="800" fill="' + MC[1] + '" font-family="Arial,sans-serif">' + pr + "</text></svg>" : "";
      txt += '<div class="game">2026 result: <b>' + ord + "</b>" + md + "</div>";
    } else if (D.P && D.P[code]) txt += '<div class="game">2026 result: <b>' + esc(D.P[code]) + "</b></div>";
    if (lg && sc.indexOf("st live") < 0) txt += lg;
    if (sc) txt += '<div class="score">' + sc + "</div>";
    if (nx) {
      var op = D.T[nx[0][2] === code ? nx[0][3] : nx[0][2]], d = new Date(nx[1]), dt = "", tm = "";
      try { dt = d.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric" }); tm = d.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", timeZoneName: "short" }); } catch (e) {}
      if (op) txt += '<div class="game">Next game: <b>vs ' + esc(op[1]) + "</b> &middot; " + esc(dt) + (tm ? " &middot; " + esc(tm) : "") + "</div>";
    }
    return { src: src, txt: txt };
  }
  function cardInit() {
    var rk = document.querySelector(".rink"); if (!rk || document.getElementById("tsCard")) return;
    var st = el("style", { id: "tsCardCss" }); st.textContent = CARD_CSS; document.head.appendChild(st);
    document.documentElement.classList.add("tscard");
    try { var cq = location.search; if (/[?&]card=center/.test(cq)) sessionStorage.removeItem("tsCardC"); else if (/[?&]card=left/.test(cq)) sessionStorage.setItem("tsCardC", "0"); if (sessionStorage.getItem("tsCardC") !== "0") document.documentElement.classList.add("tscardc");
      var vq = /[?&]cardv=(\w+)/.exec(cq); if (vq) { if (/^[1-4]$/.test(vq[1])) sessionStorage.setItem("tsCardV", vq[1]); else sessionStorage.removeItem("tsCardV"); }
      var cv = sessionStorage.getItem("tsCardV") || "2"; if (cv) document.documentElement.classList.add("tscv", "tscv" + cv); } catch (e) {}
    var card = el("div", { id: "tsCard" }); rk.appendChild(card);
    /* season record + league rank, from the league's standings (HockeyTech leagues only), cached for 10 minutes */
    var STAND = {}, HTS = { OHL: ["ohl", "f1aa699db3d81487"], WHL: ["whl", "f1aa699db3d81487"], QMJHL: ["lhjmq", "f1aa699db3d81487"], USHL: ["ushl", "e828f89b243dc43f"], PWHL: ["pwhl", "446521baf8c38984"] };
    function nrm(s) { return String(s || "").replace(/\u0153/g, "oe").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z]/g, ""); }
    function ordn(n) { var x = ["th", "st", "nd", "rd"], v = n % 100; return n + (x[(v - 20) % 10] || x[v] || x[0]); }
    function standRows(lgv) {
      var c = STAND[lgv], code = HTS[lgv]; if (!code || typeof window.scJsonp !== "function") return null;
      if (!c || (!c.p && Date.now() - c.t > 600000)) {
        STAND[lgv] = { t: c ? c.t : 0, rows: c ? c.rows : null, p: 1 };
        window.scJsonp("https://lscluster.hockeytech.com/feed/index.php?feed=statviewfeed&view=teams&groupTeamsBy=league&context=overall&site_id=0&special=false&key=" + code[1] + "&client_code=" + code[0] + "&lang=en").then(function (d) {
          var rows = [];
          (((d && d[0]) || d || {}).sections || []).forEach(function (sec) { (sec.data || []).forEach(function (r) { if (r && r.row && r.row.name) rows.push(r.row); }); });
          STAND[lgv] = { t: Date.now(), rows: rows.length ? rows : null }; sync();
        }).catch(function () { STAND[lgv] = { t: Date.now(), rows: null }; });
      }
      return c ? c.rows : null;
    }
    /* NCAA: conference standings (College Hockey News) and recent final scores (NCAA.com scoreboard), gathered every few hours
       by lineups/ncaa_extra.py into ncaa_extra.json on the "ncaa-extra" branch */
    var NCX = null, CHN_ALIAS = { ncaa_umass: "Massachusetts", ncaa_umasslowell: "Mass.-Lowell", ncaa_uconn: "Connecticut", ncaa_liu: "Long Island" };
    var MON = { Jan: 1, Feb: 2, Mar: 3, Apr: 4, May: 5, Jun: 6, Jul: 7, Aug: 8, Sep: 9, Oct: 10, Nov: 11, Dec: 12 };
    function p2(n) { return (n < 10 ? "0" : "") + n; }
    function ymd(s) { var m = /([A-Z][a-z]{2}) (\d{1,2}), (\d{4})/.exec(String(s || "").replace(/<[^>]*>/g, "")); return m && MON[m[1]] ? m[3] + "-" + p2(MON[m[1]]) + "-" + p2(+m[2]) : ""; }
    function byPrefix(list, name, field) {   // the entry whose name is the longest start of ours ("Arizona State" -> "Arizona State Sun Devils")
      var me = nrm(name), best = null, bl = 0;
      list.forEach(function (r) { var n = nrm(r[field]); if (n && me.indexOf(n) === 0 && n.length > bl) { best = r; bl = n.length; } });
      return best;
    }
    function ncStand(k, name) {
      var rows = NCX && NCX.standings; if (!rows) return null;
      if (CHN_ALIAS[k]) return rows.filter(function (r) { return r.name === CHN_ALIAS[k]; })[0] || null;
      return byPrefix(rows, name, "name");
    }
    function ncLast(k, name, date) {   // this team's final on that date (NCX.last: slug -> newest-first list of recent finals)
      var last = NCX && NCX.last; if (!last) return null;
      var seo = (window.NCSEO || {})[k], list = seo && last[seo];
      if (!list) { var all = Object.keys(last).map(function (x) { var v = last[x]; return { name: (Array.isArray(v) ? v[0] : v || {}).name, list: v }; }); var b = byPrefix(all, name, "name"); list = b && b.list; }
      if (!list) return null; if (!Array.isArray(list)) list = [list];
      return list.filter(function (g) { return g && g.date === date; })[0] || null;
    }
    function teamName(k) { var tmS = document.getElementById("team"), o = tmS && [].filter.call(tmS.options, function (x) { return x.value === k; })[0]; return o ? o.textContent : ""; }
    function fillScores() {   // a last game with no score saved: take it from the recent results when the date matches
      var L = window.L, cur = (document.getElementById("team") || {}).value, hit = false; if (!L || !NCX) return false;
      Object.keys(L).forEach(function (k) {
        var e = L[k]; if (!/^ncaa_/.test(k) || !e || e.score || !/^Last game/.test(e.game || "")) return;
        var g = ncLast(k, teamName(k) || k, ymd(e.game)); if (!g || g.us == null || g.them == null) return;
        e.score = [+g.us, +g.them]; if (k === cur) hit = true;
      });
      return hit;
    }
    fetch("https://raw.githubusercontent.com/TopSixHockey/top-six-fantasy/ncaa-extra/ncaa_extra.json?t=" + Math.floor(Date.now() / 300000)).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
      if (!j) return; NCX = j;
      if (fillScores()) { var tmS = document.getElementById("team"); if (tmS) tmS.dispatchEvent(new Event("change", { bubbles: true })); } else sync();
    }).catch(function () {});
    function recHtml() {
      var lgS = document.getElementById("league"), tmS = document.getElementById("team"); if (!lgS || !tmS) return "";
      if (/^NCAA/.test(lgS.value)) {
        var ok = tmS.options[tmS.selectedIndex], r = ok && ncStand(tmS.value, ok.textContent); if (!r) return "";
        var ind = /independ/i.test(r.conf);
        return '<div class="tcrec"><span>Season record:</span> <b>' + r.w + "-" + r.l + "-" + r.t + "</b>" + (!ind && r.rank ? " (" + ordn(r.rank) + " in " + esc(/^Atlantic Hockey/i.test(r.conf) ? "AHA" : r.conf) + ")" : "") + "</div>";
      }
      if (!HTS[lgS.value]) return "";
      var o = tmS.options[tmS.selectedIndex]; if (!o) return "";
      var rows = standRows(lgS.value); if (!rows) return "";
      var me = nrm(o.textContent), hit = null;
      rows.forEach(function (r) { var n = nrm(String(r.name).replace(/^(.*),\s*(.*)$/, "$1 $2")); if (!hit && (n === me || (n.length > 4 && me.length > 4 && (n.indexOf(me) >= 0 || me.indexOf(n) >= 0)))) hit = r; });
      if (!hit) {   // fall back to the nickname (e.g. "Sault Ste. Marie Greyhounds" vs "Soo Greyhounds"); the NTDP teams share one row
        var last = nrm(String(o.textContent).split(/\s+/).pop()), ntdp = /ntdp/.test(me);
        var cand = rows.filter(function (r) { var w = String(r.name).split(/[\s,]+/); return ntdp ? /ntdp/.test(nrm(r.name)) : nrm(w[w.length - 1]) === last; });
        if (cand.length === 1) hit = cand[0]; else return "";
      }
      var rec = (hit.wins != null ? +hit.wins || 0 : (+hit.regulation_wins || 0) + (+hit.non_reg_wins || 0)) + "-" + (+hit.losses || 0) + "-" + (hit.wins != null ? (+hit.ot_losses || 0) + (+hit.shootout_losses || 0) : +hit.non_reg_losses || 0),   /* PWHL: regulation + OT/SO wins; OT/SO losses */ rank = +hit.rank || +hit.overall_rank || 0;
      return '<div class="tcrec"><span>Season record:</span> <b>' + rec + "</b>" + (rank ? " (" + ordn(rank) + " in " + esc(lgS.value) + ")" : "") + "</div>";
    }
    function sync() {
      var lg = document.getElementById("teamLogo"), g = document.getElementById("game"), s = document.getElementById("score"), rb = document.getElementById("rankBadge");
      var tabs = [].slice.call(rk.children).filter(function (e) { return e.tagName === "BUTTON" && /Tab$/.test(e.id); });
      var src = lg && lg.getAttribute("src"), wjk = (document.getElementById("team") || {}).value || "", wj = /^wjc_/.test(wjk) ? wjCard(wjk) : null; if (wj) src = wj.src;
      var html = '<div class="tctop">' + (src ? '<img class="tclogo" alt="' + esc((lg && lg.getAttribute("alt")) || "") + '" src="' + src + '">' : "") +
        '<div class="tctxt">' + (wj ? wj.txt : recHtml()) + (g && g.textContent.trim() ? '<div class="game">' + g.innerHTML + "</div>" : "") + (s && s.textContent.trim() ? '<div class="score">' + s.innerHTML + "</div>" : "") + "</div></div>";
      // buttons (Alumni in the NCAA / Future Commitments) and, to their right, the CHL Top 10 / USCHO Top 20 badge
      var rank = rb && rb.style.display !== "none" && rb.innerHTML ? '<div class="tcrank">' + rb.innerHTML + "</div>" : "";
      if (tabs.length || rank) html += '<div class="tcbtns">' + tabs.map(function (b) { return '<button type="button" data-id="' + esc(b.id) + '">' + esc(b.textContent) + "</button>"; }).join("") + rank + "</div>";
      if (card.__h !== html) {   // compare with what was last drawn (place() adds inline styles, so the live HTML differs)
        card.__h = html; card.innerHTML = html;
        [].forEach.call(card.querySelectorAll(".tcbtns button"), function (b) { b.addEventListener("click", function () { var t = document.getElementById(b.getAttribute("data-id")); if (t) t.click(); }); });
      }
      place(); fitScore();
    }
    /* the score line stays on one line: shrink it a little if a long matchup would wrap (down to 10px), and only then let it wrap */
    function fitScore() {
      var sc = card.querySelector(".score"); if (!sc) return;
      sc.style.fontSize = ""; sc.style.whiteSpace = "";
      var fs = parseFloat(getComputedStyle(sc).fontSize) || 13;
      while (sc.scrollWidth > sc.clientWidth + 1 && fs > 10) { fs -= 0.5; sc.style.fontSize = fs + "px"; }
      if (sc.scrollWidth > sc.clientWidth + 1) { sc.style.fontSize = ""; sc.style.whiteSpace = "normal"; }
    }
    window.addEventListener("resize", fitScore);
    /* how far to move a logo so its visible part (non-transparent pixels) is centred in its box; measured once per image */
    var INK = {};
    function inkShift(img, again) {
      var src = img.currentSrc || img.src; if (!src) return [0, 0];
      if (!img.complete || !img.naturalWidth) { if (!img.__ink) { img.__ink = 1; img.addEventListener("load", function () { again(); }); } return [0, 0]; }
      var b = INK[src];
      if (b === undefined) {
        b = null;
        try {
          var nw = img.naturalWidth, nh = img.naturalHeight, k = Math.min(1, 300 / Math.max(nw, nh)), cw = Math.max(1, Math.round(nw * k)), ch = Math.max(1, Math.round(nh * k));
          var cv = document.createElement("canvas"); cv.width = cw; cv.height = ch;
          var cx = cv.getContext("2d"); cx.drawImage(img, 0, 0, cw, ch);
          var d = cx.getImageData(0, 0, cw, ch).data, x0 = cw, y0 = ch, x1 = -1, y1 = -1;
          for (var y = 0; y < ch; y++) for (var x = 0; x < cw; x++) if (d[(y * cw + x) * 4 + 3] > 24) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
          if (x1 >= 0) b = { x: (x0 + x1 + 1) / 2 / cw, y: (y0 + y1 + 1) / 2 / ch, r: nw / nh };
        } catch (e) { b = null; }   // an image from another site can't be read; leave it as is
        INK[src] = b;
      }
      if (!b) return [0, 0];
      var W = img.offsetWidth, H = img.offsetHeight, s = Math.min(W / b.r, H), rw = s * b.r, rh = s;   // object-fit: contain
      return [W / 2 - ((W - rw) / 2 + b.x * rw), H / 2 - ((H - rh) / 2 + b.y * rh)];
    }
    function place() {
      var wide = document.documentElement.classList.contains("wideprev") && window.matchMedia && matchMedia("(hover:hover) and (pointer:fine)").matches;
      card.style.left = wide ? Math.round(16 - rk.getBoundingClientRect().left) + "px" : "";
      // centred preview: as wide as the "Forwards" bar (the card is drawn 20% larger on desktop, so divide that back out)
      var sec = document.documentElement.classList.contains("tscardc") && (document.querySelector("#out .sec") || document.querySelector("#out > .empty"));   // .empty: a team with no lineup yet ("Coming Soon")
      card.style.width = sec ? Math.round(sec.getBoundingClientRect().width / (window.matchMedia && matchMedia("(min-width:601px)").matches ? 1.2 : 1)) + "px" : "";
      // centred preview: the team logo sits centred in a square at the card's left end (as tall as the card is);
      // the text and buttons are centred in the space to its right
      var lgo = sec && card.querySelector(".tclogo");
      if (lgo && card.offsetHeight) {
        for (var it = 0; it < 3; it++) {
          // capped at 30% of the card's width: on a phone the text wraps taller each time the square grows, so an
          // uncapped square kept growing and pushed the text out of sight (Sudbury: 578px of empty blue)
          var sq = Math.min(card.offsetHeight, Math.round(card.offsetWidth * 0.3)), pl = sq + "px";
          if (card.style.paddingLeft === pl) break;
          card.style.paddingLeft = pl;
        }
        var cvn = +(sessionStorage.getItem("tsCardV") || 2), tx = card.querySelector(".tctxt"), bt = card.querySelector(".tcbtns"), tp = card.querySelector(".tctop");
        if (cvn && bt && tx && tp) { if (bt.parentNode !== tx) tx.appendChild(bt); }   // the buttons share the text's left edge
        var ink = inkShift(lgo, place);   // centre what is actually drawn, not the image's (often uneven) transparent margins
        var mid = cvn && tx && tx.offsetLeft > 0 ? tx.offsetLeft / 2 : card.offsetHeight / 2;   // halfway between the card's left edge and the divider
        lgo.style.left = Math.round(mid - lgo.offsetWidth / 2 + ink[0]) + "px";
        lgo.style.top = Math.round((card.clientHeight - lgo.offsetHeight) / 2 + ink[1]) + "px";   // clientHeight: inside the border, like the logo's position
      } else if (card.style.paddingLeft) card.style.paddingLeft = "";
      // centred preview: push the lineup down so the gap under the card equals the gap above it
      var out = document.getElementById("out");
      if (out) {
        var want = "";
        if (sec && card.offsetHeight) {
          var cr = card.getBoundingClientRect(), gap = cr.top - rk.getBoundingClientRect().top, cur = parseFloat(out.style.marginTop) || 0;
          want = Math.round(cr.bottom + gap - sec.getBoundingClientRect().top + cur) + "px";
        }
        if (out.style.marginTop !== want) out.style.marginTop = want;
      }
    }
    window.addEventListener("resize", place);
    var tmr = 0, mo = new MutationObserver(function (ms) {
      if (ms.every(function (m) { return card.contains(m.target); })) return;
      clearTimeout(tmr); tmr = setTimeout(sync, 40);
    });
    window.tsCardSync = sync;
    mo.observe(rk, { childList: true, subtree: true, attributes: true, attributeFilter: ["src", "style"] });
    var gw = document.querySelector("main .bar .gwrap"); if (gw) mo.observe(gw, { childList: true, subtree: true, characterData: true });
    sync();
  }

  function init() {
    if (!window.PWHL_ON) { Object.keys(T).forEach(function (k) { if (k.indexOf("pwhl_") === 0) delete T[k]; }); L = L.filter(function (x) { return x.id !== "PWHL"; }); }
    document.documentElement.classList.add("wideprev"); /* full-width arena photo behind lineups */
    Promise.all([
      fetch("/homemap.json?v=1").then(function (r) { return r.json(); }),
      fetch("/homemap-logos.json?v=2").then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; })
    ]).then(function (res) {
      M = res[0]; P = M.proj; LOGO = res[1] || {};
      build(); addMapBtn(); navInit();
      if (isHome(location.search)) show(); else root.style.display = "none";
      var rt = 0;
      window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(function () { if (root.style.display === "none") return; measure(); var lv = state.lv; if (lv === 0) showTop(0); else if (lv === 1) pick(state.lg); else pickConf(state.cf); }, 150); });
      document.addEventListener("keydown", function (e) { if (e.key === "Escape" && root.style.display !== "none" && state.lv > 0) goBack(); });
      window.addEventListener("popstate", function () {
        if (isHome(location.search)) show(); else if (root.style.display !== "none") hide(false);
        var m2 = location.search.match(/[?&]team=([^&]+)/), tm = document.getElementById("team");
        if (m2 && tm && tm.value !== m2[1] && T[m2[1]]) { var g = T[m2[1]][2], cat = document.getElementById("cat"), lg = document.getElementById("league");
          try { cat.value = catOf(g); fire(cat); lg.value = g; fire(lg); tm.value = m2[1]; fire(tm); } catch (e) {} }
      });
    }).catch(function () { document.documentElement.classList.remove("maphome"); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
