/* Player search (header, every page): type a name to find any player on any team on the site (OHL, WHL, QMJHL, USHL, NCAA, World Juniors).
   Picking a player opens his team page (?team=<key>&pl=<number>), scrolls to his jersey and opens his pop-up. */
(function () {
  if (!window.L || !window.C) return;
  var box = document.querySelector("header .hdrRow2") || document.querySelector("header .hdrR"); if (!box || document.getElementById("tsps")) return;   /* beside the Follow pill */
  function nz(s) { return String(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9 ]/g, " ").replace(/\s+/g, " ").trim(); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function lg(k) { return k.indexOf("wjc_") === 0 ? "World Juniors" : leagueOf(k); }
  function walk(x, f) { if (!Array.isArray(x)) return; if (x.length >= 3 && typeof x[0] === "number" && typeof x[1] === "string") f(x); else x.forEach(function (y) { walk(y, f); }); }
  var ALL = null;
  function build() {
    ALL = [];
    Object.keys(L).forEach(function (k) {
      if (!C[k] || !L[k]) return; var seen = {};
      ["F", "D", "G", "S"].forEach(function (s) { walk(L[k][s], function (r) {
        if (seen[r[0]]) return; seen[r[0]] = 1;
        var d = PL[k] && PL[k][r[0]], full = r[1] + " " + r[2];
        ALL.push({ k: k, n: r[0], nm: full, s: nz(full), l: nz(r[2]), pos: (d && d.pos) || "" });
      }); });
    });
  }
  var st = document.createElement("style");
  st.textContent = "#tsps{grid-column:1/-1;grid-row:3;position:relative;margin-top:2px}#tsps .tsq{position:relative;padding:0;margin:0}#tsps svg.mg{position:absolute;left:13px;top:50%;transform:translateY(-50%);width:15px;height:15px;opacity:.75;pointer-events:none}#tspsQ{width:100%;box-sizing:border-box;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.45);border-radius:999px;color:#fff;font:inherit;font-size:.86rem;font-weight:600;padding:9px 14px 9px 36px;margin:0;outline:none;-webkit-appearance:none;appearance:none}#tspsQ::placeholder{color:rgba(255,255,255,.65);font-weight:600}#tspsQ:focus{border-color:#fff;background:rgba(255,255,255,.12)}#tspsR{display:none;position:absolute;right:0;top:calc(100% + 6px);width:max(100%,340px);max-height:min(420px,70vh);overflow:auto;background:#13203d;border:1px solid rgba(255,255,255,.25);border-radius:12px;box-shadow:0 10px 30px rgba(0,0,0,.5);z-index:3000;padding:4px}#tspsR.on{display:block}#tspsR .it{display:flex;align-items:center;gap:10px;padding:8px 10px;border-radius:8px;cursor:pointer;color:#fff;text-align:left}#tspsR .it.sel,#tspsR .it:hover{background:rgba(255,255,255,.1)}#tspsR .it img{width:26px;height:26px;object-fit:contain;flex:none}#tspsR .it .lb{width:26px;flex:none}#tspsR .t1{font-weight:700;font-size:.86rem;line-height:1.2}#tspsR .t2{font-size:.7rem;color:rgba(255,255,255,.7);line-height:1.25;margin-top:1px}#tspsR .no{padding:10px 12px;font-size:.8rem;color:rgba(255,255,255,.7)}@media(max-width:560px){#tsps{flex:1 1 100%;width:100%}#tspsR{width:100%}}.tspsHi{animation:tspsHi 2.4s ease-out 1}@keyframes tspsHi{0%,40%{filter:drop-shadow(0 0 10px #ffd34d) drop-shadow(0 0 4px #ffd34d)}100%{filter:none}}";
  document.head.appendChild(st);
  var w = document.createElement("div"); w.id = "tsps";
  w.innerHTML = '<div class="tsq"><svg class="mg" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg><input id="tspsQ" type="search" placeholder="Player search" autocomplete="off" spellcheck="false" aria-label="Search for a player"></div><div id="tspsR" role="listbox"></div>';
  box.insertBefore(w, box.firstChild);
  var q = w.querySelector("#tspsQ"), res = w.querySelector("#tspsR"), hits = [], cur = -1;
  function find(t) {
    if (!ALL) build();
    var words = nz(t).split(" ").filter(Boolean); if (!words.length) return [];
    var out = [];
    ALL.forEach(function (p) {
      var parts = p.s.split(" "), ok = words.every(function (x) { return parts.some(function (y) { return y.indexOf(x) === 0; }); });
      if (!ok) return;
      var sc = words.filter(function (x) { return parts.indexOf(x) < 0; }).length * 2 + (p.s.indexOf(nz(t)) === 0 ? 0 : 1);   /* whole-word matches first, then names that start with the search */
      out.push([sc, p]);
    });
    out.sort(function (a, b) { return a[0] - b[0] || a[1].nm.localeCompare(b[1].nm); });
    return out.slice(0, 12).map(function (x) { return x[1]; });
  }
  function paint() {
    var t = q.value.trim();
    if (t.length < 2) { res.classList.remove("on"); res.innerHTML = ""; hits = []; return; }
    hits = find(t); cur = hits.length ? 0 : -1;
    res.innerHTML = hits.length ? hits.map(function (p, i) {
      var lo = window.tsLogoSrc && window.tsLogoSrc(p.k);
      return '<div class="it' + (i === cur ? " sel" : "") + '" data-i="' + i + '" role="option">' + (lo ? '<img src="' + lo + '" alt="">' : '<span class="lb"></span>') + '<div><div class="t1">' + esc(p.nm) + '</div><div class="t2">#' + p.n + (p.pos ? " &middot; " + esc(p.pos) : "") + " &middot; " + injEsc(C[p.k][0]) + " (" + lg(p.k) + ")</div></div></div>";
    }).join("") : '<div class="no">No players found</div>';
    res.classList.add("on");
  }
  function mark() { [].forEach.call(res.querySelectorAll(".it"), function (e, i) { e.classList.toggle("sel", i === cur); if (i === cur) e.scrollIntoView({ block: "nearest" }); }); }
  function go(p) {
    if (!p) return; res.classList.remove("on"); q.blur();
    if (typeof curKey !== "undefined" && curKey === p.k && document.getElementById("out") && document.getElementById("out").offsetParent && !/[?&]nhl/.test(location.search)) { focusP(p.n); return; }
    location.href = "/?team=" + encodeURIComponent(p.k) + "&pl=" + p.n;
  }
  q.addEventListener("input", paint);
  q.addEventListener("focus", function () { if (q.value.trim().length >= 2) paint(); });
  q.addEventListener("keydown", function (e) {
    if (e.key === "ArrowDown" && hits.length) { cur = (cur + 1) % hits.length; mark(); e.preventDefault(); }
    else if (e.key === "ArrowUp" && hits.length) { cur = (cur - 1 + hits.length) % hits.length; mark(); e.preventDefault(); }
    else if (e.key === "Enter") { go(hits[cur]); e.preventDefault(); }
    else if (e.key === "Escape") { res.classList.remove("on"); q.blur(); }
  });
  res.addEventListener("mousedown", function (e) { var it = e.target.closest(".it"); if (it) { e.preventDefault(); go(hits[+it.getAttribute("data-i")]); } });
  document.addEventListener("mousedown", function (e) { if (!w.contains(e.target)) res.classList.remove("on"); });
  /* keep the pop-up open after the jump: scrolling moves the page under a still mouse, which would otherwise close it at once; it closes normally after a real mouse move or a tap */
  function hold() {
    if (typeof hidePop !== "function" || window.__tspsHold) return;
    var orig = hidePop, dist = 0; window.__tspsHold = 1;
    window.hidePop = hidePop = function () { if (window.__tspsHold) return; orig.apply(this, arguments); };
    function mv(e) { dist += Math.abs(e.movementX || 0) + Math.abs(e.movementY || 0); if (dist > 40) done(); }
    function done() { window.__tspsHold = 0; window.hidePop = hidePop = orig; document.removeEventListener("mousemove", mv, true); document.removeEventListener("pointerdown", done, true); }
    document.addEventListener("mousemove", mv, true); document.addEventListener("pointerdown", done, true);
  }
  /* arriving from a search: scroll to the player and open his pop-up */
  function focusP(n) {
    var tries = 0;
    (function look() {
      var out = document.getElementById("out"), el = out && out.querySelector('.hv[data-n="' + n + '"]');
      if (!el || !el.offsetParent) { if (++tries < 40) setTimeout(look, 150); return; }
      /* the site closes pop-ups on scroll, so open it only once scrolling has stopped (re-centring if the page shifted while loading) */
      el.scrollIntoView({ block: "center" });
      var last = Date.now(), again = 0;
      function onS() { last = Date.now(); }
      window.addEventListener("scroll", onS, { passive: true });
      (function settle() {
        if (Date.now() - last < 400) { setTimeout(settle, 100); return; }
        var r = el.getBoundingClientRect(), off = r.top + r.height / 2 - window.innerHeight / 2;
        if (Math.abs(off) > 60 && again++ < 3) { el.scrollIntoView({ block: "center" }); last = Date.now(); setTimeout(settle, 100); return; }
        window.removeEventListener("scroll", onS);
        var svg = el.querySelector("svg"); if (svg) { svg.classList.remove("tspsHi"); void svg.offsetWidth; svg.classList.add("tspsHi"); }
        if (typeof showPop === "function") { showPop(el); hold(); }
      })();
    })();
  }
  var m = /[?&]pl=(\d+)/.exec(location.search);
  if (m) { focusP(m[1]); try { history.replaceState(null, "", location.href.replace(/([?&])pl=\d+&?/, "$1").replace(/[?&]$/, "")); } catch (e) {} }
})();
