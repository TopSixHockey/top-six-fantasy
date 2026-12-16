# NHL jersey templates (Top Six Hockey)

The jerseys used in **Alumni in the NHL**. Every NHL team gets one template sheet from Shane:
example jersey, blank jersey, numbers 0-9 and letters A-Z.

Files here:
- `tpl_<team>.png` - Shane's original template sheets (the database of templates). `tpl_cbj_col.png` is the old shared Columbus/Colorado sheet, no longer used (they now have tpl_cbj.png and tpl_col.png).
- `nhl_<team>.webp`, `nhl_<team>d.webp`, `nhl_<team>l.webp` - the blank jersey, number sheet and letter sheet the site draws with.
- `cfg.py` - one line per team: template file, the example name and number, and crop boxes when the sheet layout differs (e.g. letters on the left: dx/lx swapped; italic fonts: cc=1 with negative gaps gl/gd; sleeve numbers measured by hand: slo; name on a nameplate: nmo + np; hem lost by GrabCut: grow=1; shoulder numbers: sk=['r70','r-70'] rotates them (ssx sets their width); sleeve numbers in another colour: sleeve_fill, which writes nhl_<team>s.webp).
- `cut.py` -> `params.py` -> `build_js.py` - cut the template, measure where the name, number and sleeve numbers go, and write `nhl_j2.js` (the entries in index.html between the NHL JERSEYS markers). `mock.py` renders previews next to the template.

Adding a team: save its sheet as `tpl_<abbr>.png`, add a line to `cfg.py` (team name exactly as in NHL_C), run
`python3 cut.py <ABBR> && python3 params.py && python3 mock.py <ABBR> && python3 build_js.py`, check `mock.jpg`,
then upload the three webp files and replace the NHL JERSEYS block in index.html.

Teams done: ANA BOS BUF CAR CBJ CGY CHI COL DAL DET EDM FLA LAK MIN MTL NJD NSH NYI NYR OTT PHI PIT SEA SJS STL TBL TOR UTA VAN VGK WPG WSH.
All 32 NHL teams have jerseys.
