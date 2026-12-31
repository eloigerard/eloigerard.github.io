#!/usr/bin/env python3
"""Generate every public artifact from data.json — the single source.
Outputs: index.html, profile.json, llms.txt, agent-card.json,
README-profile.md, sitemap.xml, robots.txt, work/index.html,
work/immersia/index.html, cv/index.html, profile/index.html (alias),
portfolio.json, work.md,
assets/site.css, design-tokens.json.
Generalist public profile, no offers, no prices, no plain-text email
(Eloi, 2026-12-29). The contact address is assembled in the browser
only when a human clicks the reveal button; agents use the MCP server."""
import json, html, pathlib
HERE = pathlib.Path(__file__).parent
D = json.loads((HERE / "data.json").read_text())
E = html.escape
IMG = D["url"] + "eloi.jpg"

# ---------- Analytics (Google Tag Manager) ----------
# One GTM container shared with the other properties (data.json "analytics").
# When gtm_id is set, the official snippet is injected on every generated page
# (head + first child of body); the tags themselves live inside the container.
GTM = D.get("analytics", {}).get("gtm_id", "")
_gtm_head = """<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','%s');</script>
<!-- End Google Tag Manager -->""" % GTM
_gtm_body = """<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=%s"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->""" % GTM
DESC = (f"{D['name']} — {D['title']}. {D['headline']} "
        "Brussels, Shanghai, Los Angeles, New York.")

# ---------- Design system (one token set for every page) ----------
# Tokens live in data.json ("design"); this block renders them as CSS custom
# properties + design-tokens.json, then one shared stylesheet. Components use
# var(--...) only: no colour, font or size literals outside the token block.
DSN = D["design"]

def _vars(prefix, group):
    return "".join(f"--{prefix}-{k}:{v};" for k, v in group.items())

_token_css = ":root{color-scheme:light dark;" + _vars("color", DSN["color"]["light"])
for _group in ("font", "text", "leading", "tracking", "weight", "space", "radius", "shadow", "layout", "border"):
    _token_css += _vars(_group, DSN[_group])
_token_css += "}"
_token_css += "@media(prefers-color-scheme:dark){:root{" + _vars("color", DSN["color"]["dark"]) + "}}"

COMPONENT_CSS = """
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--color-bg);color:var(--color-text);
font:var(--text-base)/var(--leading-body) var(--font-serif);
font-optical-sizing:auto;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
main{max-width:var(--layout-wide);margin:0 auto;padding:var(--space-2xl) var(--layout-gutter) var(--space-4xl)}
body::after{content:"";position:fixed;inset:0;z-index:9999;pointer-events:none;opacity:.025;
background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.82' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.brand,h1,h2,h3,.lede,.index .t,.project h2,.cols h2{font-family:var(--font-display);
font-optical-sizing:auto;line-height:var(--leading-heading)}
h1,h2,h3,.brand,.index .t,.project h2,.cols h2{font-weight:var(--weight-bold)}
h1{font-size:var(--text-display);line-height:var(--leading-display);
letter-spacing:var(--tracking-tight);max-width:14ch;margin:0 0 var(--space-lg);text-wrap:balance}
h2{font-size:var(--text-h2);margin:0 0 1rem;letter-spacing:0;text-wrap:balance}
h3{font-size:var(--text-h3);margin:0 0 var(--space-xs)}
p{text-wrap:pretty}
a{color:var(--color-accent);text-underline-offset:.18em;text-decoration-thickness:1px;
text-decoration-color:color-mix(in oklab,var(--color-accent),transparent 55%);transition:color .2s ease}
a:hover{text-decoration-color:var(--color-accent)}
a:focus-visible,button:focus-visible{outline:var(--border-focus) solid var(--color-accent);outline-offset:3px;border-radius:3px}
.top{display:flex;justify-content:space-between;align-items:baseline;gap:1rem;flex-wrap:wrap;
font-family:var(--font-sans);font-size:var(--text-small);
padding-bottom:var(--space-lg);border-bottom:var(--border-width) solid var(--color-line)}
.top .brand{font-size:1.12rem;letter-spacing:var(--tracking-tight)}
.top nav{display:flex;gap:var(--space-xl);flex-wrap:wrap}
.top a{position:relative;color:var(--color-text);text-decoration:none;padding-bottom:.2rem}
.top a::after{content:"";position:absolute;left:0;right:100%;bottom:0;height:2px;
background:var(--color-accent);transition:right .3s cubic-bezier(.22,1,.36,1)}
.top a:hover{color:var(--color-accent)}
.top a:hover::after,.top a[aria-current="page"]::after{right:0}
.top a[aria-current="page"]{color:var(--color-accent);font-weight:var(--weight-bold)}
.page-hero{position:relative;padding:var(--space-3xl) 0 var(--space-2xl)}
.page-hero::before{content:"";position:absolute;z-index:-1;left:-14vw;top:-6rem;width:72vw;height:140%;
background:radial-gradient(58% 60% at 22% 28%,color-mix(in oklab,var(--color-accent),transparent 90%),transparent 72%);
pointer-events:none}
.page-hero .lede{margin-bottom:var(--space-md)}
.page-hero--interior{padding:var(--space-2xl) 0 var(--space-xl)}
.page-hero--interior h1{font-size:var(--text-h1-page);max-width:24ch;line-height:1.15;
letter-spacing:var(--tracking-tight);margin-bottom:var(--space-md)}
.eyebrow{font-family:var(--font-sans);letter-spacing:var(--tracking-wide);text-transform:uppercase;
font-size:var(--text-eyebrow);color:var(--color-accent);font-weight:var(--weight-bold);margin:0 0 1rem}
.lede{font-size:var(--text-lede);max-width:var(--layout-measure);margin:0 0 1rem;
line-height:1.4;letter-spacing:var(--tracking-tight)}
.note,.muted{color:var(--color-muted)}.note{max-width:var(--layout-measure)}
.measure{max-width:var(--layout-measure)}
.role{font-family:var(--font-sans);font-weight:var(--weight-semibold);margin:var(--space-xs) 0}
.place{font-family:var(--font-sans);color:var(--color-muted);margin:0}
.hero-grid{display:grid;grid-template-columns:1fr auto;gap:var(--space-2xl);align-items:center}
.hero-grid img{width:var(--layout-avatar);height:var(--layout-avatar);border-radius:var(--radius-round);
object-fit:cover;border:var(--border-focus) solid var(--color-line);box-shadow:var(--shadow-md);
transition:transform .5s cubic-bezier(.22,1,.36,1)}
.hero-grid img:hover{transform:scale(1.03) rotate(-1.2deg)}
section.block{margin-top:var(--space-4xl)}
.section-head{display:flex;justify-content:space-between;align-items:baseline;gap:1rem;flex-wrap:wrap;
border-top:var(--border-width) solid var(--color-line);padding-top:var(--space-xl);margin-bottom:1.25rem}
.section-head h2{margin:0}
.section-head a{font-family:var(--font-sans);font-size:var(--text-small);text-decoration:none;
color:var(--color-accent);font-weight:var(--weight-semibold)}
.section-head a:hover{text-decoration:underline;text-underline-offset:.25em}
ul.plain{list-style:none;padding:0;margin:0}ul.plain li{margin:var(--space-sm) 0}
ul.plain code{background:var(--color-panel);border:var(--border-width) solid var(--color-line);
border-radius:6px;padding:.06rem .42rem;font-size:.9em}
.timeline{list-style:none;padding:0;margin:0}.timeline li{display:flex;gap:1.5rem;margin:1.6rem 0}
.when{flex:0 0 var(--layout-when);color:var(--color-muted);font-family:var(--font-sans);font-size:.9rem}
.when span{display:block}
.timeline p,.card p{margin:var(--space-xs) 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(var(--layout-card-min),1fr));
gap:1rem;margin:var(--space-lg) 0}
.card{background:var(--color-surface);border:var(--border-width) solid var(--color-line);
border-radius:var(--radius-card);padding:1.15rem var(--space-lg);box-shadow:var(--shadow-sm);
transition:transform .3s cubic-bezier(.22,1,.36,1),box-shadow .3s ease}
.card:hover{transform:translateY(-3px);box-shadow:var(--shadow-md)}
.card h3{margin:0 0 var(--space-sm)}.card p{margin:0}
button{font-family:var(--font-sans);font-size:.95rem;font-weight:var(--weight-semibold);
background:var(--color-accent);color:var(--color-on-accent);border:0;border-radius:var(--radius-pill);
padding:.62rem 1.35rem;cursor:pointer;
transition:transform .15s ease,box-shadow .22s ease,background .2s ease}
button:hover{transform:translateY(-1px);box-shadow:var(--shadow-md)}
button:active{transform:translateY(0) scale(.97);box-shadow:none}
code{font-size:.92em}
.index{list-style:none;padding:0;margin:0;border-top:var(--border-width) solid var(--color-line)}
.index li{border-bottom:var(--border-width) solid var(--color-line)}
.index a{display:grid;grid-template-columns:3.5rem 1fr auto;gap:1rem;align-items:baseline;
padding:1.1rem var(--space-sm);color:var(--color-text);text-decoration:none;border-radius:8px;
transition:background .25s ease,padding-left .25s ease}
.index a:hover{background:color-mix(in oklab,var(--color-panel),transparent 35%);padding-left:var(--space-md)}
.index .n{color:var(--color-muted);font-family:var(--font-sans);font-size:.9rem}
.index .t{font-size:var(--text-index)}
.index .s{color:var(--color-muted);font-family:var(--font-sans)}
.project{display:grid;grid-template-columns:1fr 1fr;gap:var(--space-2xl);align-items:center;
padding:4rem 0;border-bottom:var(--border-width) solid var(--color-line)}
.project:nth-child(even) figure{order:2}
figure{margin:0;background:var(--color-panel);border:var(--border-width) solid var(--color-line);
border-radius:var(--radius-panel);padding:1.5rem;color:var(--color-accent);box-shadow:var(--shadow-sm)}
figure.hero-figure{margin-bottom:var(--space-2xl)}
figure svg{width:100%;height:auto;display:block}
figure text{font-family:var(--font-sans);font-size:11px;letter-spacing:.14em;fill:var(--color-muted)}
figcaption{font-family:var(--font-sans);font-size:var(--text-caption);
color:var(--color-muted);margin-top:1rem}
.meta{font-family:var(--font-sans);font-size:.88rem;color:var(--color-muted);
letter-spacing:var(--tracking-meta);text-transform:uppercase}
.project h2{font-size:var(--text-h2-lg);margin:var(--space-sm) 0 var(--space-xs);letter-spacing:var(--tracking-tight)}
.subtitle{font-size:var(--text-subtitle);color:var(--color-accent);margin:0 0 1rem;font-style:italic}
.facts{list-style:none;padding:0;margin:1rem 0}
.facts li{padding:var(--space-sm) 0 var(--space-sm) 1.2rem;position:relative;
border-top:var(--border-width) solid var(--color-line)}
.facts li::before{content:"—";position:absolute;left:0;color:var(--color-accent)}
.status{background:var(--color-surface);border:var(--border-width) solid var(--color-line);
border-radius:var(--radius-card);padding:.9rem 1.1rem;box-shadow:var(--shadow-sm)}
.links{font-family:var(--font-sans);font-size:.95rem}.links a{margin-right:var(--space-lg)}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:var(--space-2xl);margin:var(--space-2xl) 0}
.cols h2{font-size:1.4rem;margin:0 0 .6rem}
.contact-band{margin-top:var(--space-4xl);border-top:var(--border-width) solid var(--color-line);
padding-top:var(--space-xl)}
footer{margin-top:var(--space-3xl);padding-top:1.5rem;
border-top:var(--border-width) solid var(--color-line);color:var(--color-muted);font-size:.95rem;
display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap}
footer nav{display:flex;gap:var(--space-lg);flex-wrap:wrap;font-family:var(--font-sans);font-size:var(--text-small)}
footer a{color:var(--color-muted)}footer a:hover{color:var(--color-accent)}
@media(max-width:760px){.project,.cols,.hero-grid{grid-template-columns:1fr}
.project:nth-child(even) figure{order:0}
.index a{grid-template-columns:2.5rem 1fr}.index .s{display:none}
.page-hero::before{left:-30vw;width:160vw}}
@media(max-width:560px){.timeline li{flex-direction:column;gap:var(--space-xs)}.when{flex:none}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
.project--flagship{border-top:var(--border-width) solid var(--color-accent);padding-top:var(--space-xl)}
.project--flagship h2{font-size:var(--text-display)}
.project--supporting h2{font-size:var(--text-h2)}
.tier{font-family:var(--font-sans);font-size:var(--text-eyebrow);letter-spacing:var(--tracking-wide);text-transform:uppercase;color:var(--color-accent)}
@media print{.top,.contact-band,footer{display:none}body{background:#fff;color:#000}
main{max-width:none;padding:0}h1{font-size:2.2rem}a{color:#000;text-decoration:none}
.page-hero::before{display:none}}
"""


# ---------- Motion layer (design-system driven, feature-detected, off by flag) ----------
# Every effect is gated by data.json "motion" AND by native feature detection
# (@supports / prefers-reduced-motion), so unsupported or reduced-motion browsers
# simply load the plain, fully-visible page. No library, no audio (D7).
MOTION = D.get("motion", {})
MCP = D.get("mcp", {})
MCP_ENDPOINT = MCP.get("endpoint", "")

_mcss = ""
if MOTION.get("view_transitions"):
    _mcss += """
/* Cross-document View Transitions (Chromium/Safari 18.2+; ignored elsewhere) */
@view-transition{navigation:auto}
::view-transition-old(root){animation-duration:.26s;animation-timing-function:ease}
::view-transition-new(root){animation-duration:.5s;animation-timing-function:cubic-bezier(.22,1,.36,1)}
.top .brand{view-transition-name:brand}
.page-hero{view-transition-name:hero}
"""
if MOTION.get("scroll_reveal"):
    _mcss += """
/* One orchestrated load: the hero settles in sequence (reduced-motion safe) */
@media(prefers-reduced-motion:no-preference){
.page-hero>*{animation:rise .62s cubic-bezier(.22,1,.36,1) both}
.page-hero>*:nth-child(2){animation-delay:.07s}
.page-hero>*:nth-child(3){animation-delay:.14s}
.page-hero>*:nth-child(4){animation-delay:.2s}
@keyframes rise{from{opacity:0;transform:translateY(1.05rem)}to{opacity:1;transform:none}}
/* Native scroll-driven reveal, only where supported */
@supports(animation-timeline:view()){
section.block,.project,.card,.index li{animation:reveal linear both;
animation-timeline:view();animation-range:entry 0% cover 22%}
@keyframes reveal{from{opacity:0;transform:translateY(1.4rem)}to{opacity:1;transform:none}}
}}
"""
MOTION_CSS = _mcss

MOTION_JS = ""  # D7: no ambient audio; signature is typographic/diagrammatic

# ---------- World layer: the site inside the splat (spike, Eloi 2026-12-31) ----------
# One world, Quest-style: the home page lives by default inside a Gaussian-splat
# interior. The DOM panels ARE the site (real text, links, buttons); the fixed
# canvas is only the environment. Scroll drives the camera down the nave,
# horizontal scroll moves laterally, drag looks around. The splat loads deferred
# after first paint; save-data / slow / no-WebGL2 / reduced-motion keep the flat
# site with zero information loss. data.json "splat".enabled=false removes it all.
SPLAT = D.get("splat", {})
WORLD = bool(SPLAT.get("enabled"))
_g = SPLAT.get("grade", {})
_grade = ("filter:sepia(%s) saturate(%s) contrast(%s) brightness(%s);"
          % (_g.get("sepia", 0), _g.get("saturate", 1),
             _g.get("contrast", 1), _g.get("brightness", 1))) if WORLD else ""
WORLD_CSS = ("""
/* World: every page lives inside the splat; DOM panels are the site */
html:has(body.world){scroll-snap-type:y mandatory}
body.world{background:var(--color-bg)}
.world-bg{position:fixed;inset:0;z-index:0;overflow:hidden;pointer-events:none;
background:radial-gradient(90% 70% at 50% 32%,color-mix(in oklab,var(--color-accent),transparent 78%),transparent 70%),linear-gradient(180deg,color-mix(in oklab,var(--color-panel),var(--color-bg) 30%),var(--color-bg))}
.world-bg canvas{width:100%;height:100%;display:block;opacity:0;transition:opacity 1.6s ease;__GRADE__}
body.world-on .world-bg canvas{opacity:1}
.world-veil{position:fixed;inset:0;z-index:1;pointer-events:none;
background:linear-gradient(180deg,color-mix(in oklab,var(--color-bg),transparent 55%),transparent 26%,transparent 72%,color-mix(in oklab,var(--color-bg),transparent 45%))}
body.world main{position:relative;z-index:2;max-width:none;padding:0}
.station{height:100svh;scroll-snap-align:start;scroll-snap-stop:always;
display:grid;place-items:center;
padding:var(--space-xl) var(--layout-gutter) var(--space-xl) calc(var(--layout-gutter) + 10rem)}
.panel{width:min(var(--layout-wide),100%);max-width:52rem;
max-height:calc(100svh - var(--space-3xl));overflow-y:auto;overscroll-behavior:contain;
scrollbar-width:thin;
background:color-mix(in oklab,var(--color-surface),transparent 10%);
backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);
border:var(--border-width) solid var(--color-line);border-radius:var(--radius-panel);
box-shadow:var(--shadow-md);padding:var(--space-2xl) var(--space-2xl) var(--space-xl);
will-change:transform,opacity}
.panel--wide{max-width:60rem}
.panel .page-hero{padding:0}
.panel .page-hero::before{display:none}
.panel section.block,.panel .contact-band{margin-top:0}
.panel .section-head{border-top:0;padding-top:0}
.panel .project{padding:var(--space-lg) 0;border-bottom:0}
.panel footer{margin-top:var(--space-xl)}
.station-nav{position:fixed;z-index:10;left:var(--layout-gutter);top:50%;transform:translateY(-50%);
display:flex;flex-direction:column;gap:var(--space-sm);align-items:flex-start;
max-height:96svh;overflow-y:auto;scrollbar-width:none;
font-family:var(--font-sans);font-size:var(--text-caption)}
.station-nav .nav-brand{background:none;border:0;backdrop-filter:none;-webkit-backdrop-filter:none;font-family:var(--font-display);font-weight:var(--weight-bold);
font-size:1.05rem;color:var(--color-text);text-decoration:none;margin-bottom:var(--space-sm);
text-shadow:0 1px 12px var(--color-bg)}
.station-nav .nav-pages{display:flex;flex-direction:column;gap:var(--space-sm);align-items:flex-start;
padding-bottom:var(--space-md);margin-bottom:var(--space-xs);
border-bottom:var(--border-width) solid var(--color-line)}
.station-nav a,.station-nav button{background:color-mix(in oklab,var(--color-surface),transparent 18%);
color:var(--color-muted);border:var(--border-width) solid var(--color-line);
border-radius:var(--radius-pill);padding:.32rem .8rem;font-weight:var(--weight-semibold);
text-decoration:none;backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);box-shadow:none}
.station-nav a[aria-current="page"],.station-nav button[aria-current="true"]{
color:var(--color-on-accent);background:var(--color-accent);border-color:var(--color-accent)}
.world-hint{position:fixed;z-index:10;left:50%;bottom:var(--space-lg);transform:translateX(-50%);
font-family:var(--font-sans);font-size:var(--text-caption);color:var(--color-muted);
background:color-mix(in oklab,var(--color-surface),transparent 22%);
border:var(--border-width) solid var(--color-line);border-radius:var(--radius-pill);
padding:.35rem 1rem;pointer-events:none;white-space:nowrap;
backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);transition:opacity .6s ease}
body.world-deep .world-hint{opacity:0}
body.world-dragging,body.world-dragging *{user-select:none;-webkit-user-select:none;cursor:grabbing}
@media(orientation:portrait){
.station{padding:var(--space-md) var(--space-md) var(--space-md) calc(var(--space-md) + 5.6rem)}
.panel{max-width:100%;max-height:calc(100svh - var(--space-xl));
padding:var(--space-xl) var(--space-lg) var(--space-lg)}
.station-nav{left:var(--space-sm);font-size:.72rem}
.station-nav .nav-brand{font-size:.85rem;max-width:4.6rem;line-height:1.15}
.station-nav a,.station-nav button{padding:.24rem .5rem}
.world-hint{display:none}
.panel .hero-grid img{width:calc(var(--layout-avatar)*.62);height:calc(var(--layout-avatar)*.62)}}
@media(prefers-reduced-motion:reduce){.world-bg canvas{transition:none}
html:has(body.world){scroll-snap-type:none}}
@media print{html:has(body.world){scroll-snap-type:none}
.world-bg,.world-veil,.station-nav,.world-hint{display:none!important}
body.world main{position:static}
.station{height:auto;display:block;padding:0}
.panel{opacity:1!important;transform:none!important;max-height:none;overflow:visible;background:transparent;border:0;box-shadow:none;
backdrop-filter:none;-webkit-backdrop-filter:none;padding:0 0 var(--space-xl);max-width:none}}
""".replace("__GRADE__", _grade)) if WORLD else ""

def world_js(prefix=""):
    if not WORLD:
        return ""
    cfg = json.dumps({
        "lib": SPLAT.get("lib", "https://esm.sh/gsplat@1.2.9"),
        "url": prefix + SPLAT.get("url", ""), "lookDir": SPLAT.get("lookDir", [0, 0, -1]),
        "pathStart": SPLAT.get("pathStart", 0.62), "pathEnd": SPLAT.get("pathEnd", 0.38),
        "lateralMax": SPLAT.get("lateralMax", 0.16), "eyeHeight": SPLAT.get("eyeHeight", 0.08),
    })
    return """<script>
(function () {
  'use strict';
  var CFG = __CFG__;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var stations = Array.prototype.slice.call(document.querySelectorAll('.station'));
  var panels = stations.map(function (s) { return s.querySelector('.panel'); });
  var navBtns = Array.prototype.slice.call(document.querySelectorAll('.station-nav button[data-station]'));
  var progress = 0, lateral = 0, lateralTarget = 0;
  var lookYaw = 0, lookPitch = 0, lookYawT = 0, lookPitchT = 0, dragging = false;
  var current = 0, paging = false, pageAnim = 0, wheelAcc = 0, wheelLockUntil = 0;

  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function stationY(i) { return stations[i] ? stations[i].offsetTop : 0; }

  function onScroll() {
    var max = document.documentElement.scrollHeight - innerHeight;
    progress = max > 0 ? clamp(scrollY / max, 0, 1) : 0;
    document.body.classList.toggle('world-deep', progress > 0.04);
    var mid = innerHeight / 2, best = 0, bestD = 1e9;
    stations.forEach(function (s, i) {
      var r = s.getBoundingClientRect();
      var d = (r.top + r.height / 2 - mid) / innerHeight;
      if (Math.abs(d) < bestD) { bestD = Math.abs(d); best = i; }
      if (!reduce && panels[i]) {
        var ad = Math.min(Math.abs(d), 1);
        panels[i].style.transform = 'translateY(' + (-d * 26).toFixed(1) + 'px) scale(' + (1 - ad * 0.035).toFixed(3) + ')';
        panels[i].style.opacity = (1 - ad * 0.5).toFixed(3);
      }
    });
    if (!paging) current = best;
    navBtns.forEach(function (b, i) { b.setAttribute('aria-current', i === best ? 'true' : 'false'); });
  }
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', onScroll);

  /* Paging: one gesture, one station, settled cleanly. Camera follows scroll. */
  function goTo(i) {
    i = clamp(i, 0, stations.length - 1);
    current = i;
    var target = stationY(i);
    if (reduce || Math.abs(target - scrollY) < 2) { scrollTo(0, target); onScroll(); return; }
    paging = true;
    cancelAnimationFrame(pageAnim);
    var startY = scrollY, t0 = performance.now(), dur = 620;
    (function step(t) {
      var k = clamp((t - t0) / dur, 0, 1);
      var e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      scrollTo(0, startY + (target - startY) * e);
      if (k < 1) pageAnim = requestAnimationFrame(step);
      else { paging = false; wheelLockUntil = performance.now() + 180; onScroll(); }
    })(t0);
  }
  navBtns.forEach(function (b, i) { b.addEventListener('click', function () { goTo(i); }); });

  function panelCanScroll(el, dy) {
    var p = el && el.closest ? el.closest('.panel') : null;
    if (!p || p.scrollHeight <= p.clientHeight + 2) return false;
    if (dy > 0) return p.scrollTop + p.clientHeight < p.scrollHeight - 2;
    if (dy < 0) return p.scrollTop > 2;
    return false;
  }
  addEventListener('wheel', function (e) {
    if (e.ctrlKey) return; /* pinch zoom stays native */
    var dx = e.deltaX, dy = e.deltaY;
    if (e.shiftKey && Math.abs(dy) > Math.abs(dx)) dx = dy;
    if (Math.abs(dx) > Math.abs(dy) * 1.2 && Math.abs(dx) > 2) {
      e.preventDefault();
      lateralTarget = clamp(lateralTarget + dx * 0.0016, -1, 1);
      return;
    }
    if (!dy || panelCanScroll(e.target, dy)) return; /* long panel scrolls inside */
    e.preventDefault();
    if (paging || performance.now() < wheelLockUntil) return;
    wheelAcc += dy;
    if (Math.abs(wheelAcc) < 36) return;
    var dir = wheelAcc > 0 ? 1 : -1;
    wheelAcc = 0;
    goTo(current + dir);
  }, { passive: false });

  addEventListener('keydown', function (e) {
    if (e.target.closest('input,textarea,select,[contenteditable]')) return;
    var k = e.key;
    if (k === 'ArrowDown' || k === 'PageDown' || (k === ' ' && !e.target.closest('button,a'))) {
      e.preventDefault(); goTo(current + 1);
    } else if (k === 'ArrowUp' || k === 'PageUp') { e.preventDefault(); goTo(current - 1); }
    else if (k === 'Home') { e.preventDefault(); goTo(0); }
    else if (k === 'End') { e.preventDefault(); goTo(stations.length - 1); }
  });

  /* In-page anchors land on their station, never between stations. */
  document.querySelectorAll('a[href^="#"]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var id = a.getAttribute('href').slice(1);
      var el = id && document.getElementById(id);
      var st = el && el.closest('.station');
      if (st) { e.preventDefault(); goTo(stations.indexOf(st)); history.replaceState(null, '', '#' + id); }
    });
  });
  if (location.hash.length > 1) {
    var el0 = document.getElementById(location.hash.slice(1));
    var st0 = el0 && el0.closest('.station');
    if (st0) { current = stations.indexOf(st0); scrollTo(0, stationY(current)); }
  }
  onScroll();

  /* Drag on the environment = look around. No roll, pitch hard-bounded:
     the ceiling can never end up below. Gentle return to the station view. */
  var dragX = 0, dragY = 0, dragMoved = 0;
  addEventListener('pointerdown', function (e) {
    if (e.pointerType === 'touch') return; /* touch swipes page via snap */
    if (e.target.closest('.panel,.station-nav,a,button')) return;
    dragging = true; dragMoved = 0; dragX = e.clientX; dragY = e.clientY;
    document.body.classList.add('world-dragging'); e.preventDefault();
  });
  addEventListener('pointermove', function (e) {
    if (!dragging) return;
    dragMoved += Math.abs(e.clientX - dragX) + Math.abs(e.clientY - dragY);
    if (dragMoved < 4) return;
    lookYawT = clamp(lookYawT + (e.clientX - dragX) * 0.0016, -0.5, 0.5);
    lookPitchT = clamp(lookPitchT + (e.clientY - dragY) * 0.0011, -0.24, 0.24);
    dragX = e.clientX; dragY = e.clientY;
  });
  ['pointerup', 'pointercancel'].forEach(function (t) {
    addEventListener(t, function () { dragging = false; document.body.classList.remove('world-dragging'); });
  });

  /* Progressive world load: info first, ambiance after. */
  var conn = navigator.connection || {};
  var slow = conn.saveData || /(^|-)2g$/.test(conn.effectiveType || '');
  var okgl = false;
  try { okgl = !!(window.WebGL2RenderingContext && document.createElement('canvas').getContext('webgl2')); } catch (e) { okgl = false; }
  if (reduce || slow || !okgl || !CFG || !CFG.url) return; /* flat panels, zero loss */

  function start() {
    import(CFG.lib).then(function (SPLAT) { return boot(SPLAT); }).catch(function () { /* stay flat */ });
  }
  if ('requestIdleCallback' in window) requestIdleCallback(start, { timeout: 2500 });
  else addEventListener('load', function () { setTimeout(start, 350); });

  function boot(SPLAT) {
    var host = document.getElementById('world-bg');
    var renderer = new SPLAT.WebGLRenderer();
    host.appendChild(renderer.canvas);
    var scene = new SPLAT.Scene();
    var camera = new SPLAT.Camera();
    function size() {
      var dpr = Math.min(devicePixelRatio || 1, 1.5);
      var w = Math.round(innerWidth * dpr), h = Math.round(innerHeight * dpr);
      renderer.setSize(w, h); camera.data.setSize(w, h);
      var aspect = innerWidth / innerHeight;
      var fovY = aspect < 1 ? 1.02 : 0.86;
      camera.data.fy = (h / 2) / Math.tan(fovY / 2);
      camera.data.fx = camera.data.fy;
      camera.data.near = 0.08; camera.data.far = 80;
    }
    size(); addEventListener('resize', size);
    return SPLAT.Loader.LoadAsync(CFG.url, scene).then(function (splat) {
      var b = splat.bounds, center = b.center(), sz = b.size();
      var half = new SPLAT.Vector3(Math.abs(sz.x) / 2, Math.abs(sz.y) / 2, Math.abs(sz.z) / 2);
      var ld = CFG.lookDir || [0, 0, -1];
      var fwd = new SPLAT.Vector3(ld[0], ld[1], ld[2]).normalize();
      var right = fwd.clone().cross(new SPLAT.Vector3(0, 1, 0)).normalize();
      var hd = Math.min(half.x, half.z);
      var eye = center.y + (CFG.eyeHeight || 0) * half.y;
      var camPos = null;
      document.body.classList.add('world-on');
      (function loop() {
        requestAnimationFrame(loop);
        if (document.hidden) return;
        lateral += (lateralTarget - lateral) * 0.06;
        if (!dragging) { lookYawT *= 0.985; lookPitchT *= 0.985; }
        lookYaw += (lookYawT - lookYaw) * 0.08;
        lookPitch += (lookPitchT - lookPitch) * 0.08;
        var along = (-CFG.pathStart + progress * (CFG.pathStart + CFG.pathEnd)) * hd;
        var target = center.clone()
          .add(fwd.clone().multiply(along))
          .add(right.clone().multiply(lateral * CFG.lateralMax * half.x * 2));
        target = new SPLAT.Vector3(target.x, eye, target.z);
        if (!camPos) camPos = target.clone();
        camPos = camPos.lerp(target, 0.07);
        camera.position = camPos;
        /* Yaw around world Y, then pitch around local X: no roll ever,
           ceiling stays up (gsplat LookRotation is shortest-arc = roll). */
        var qYaw = SPLAT.Quaternion.FromAxisAngle(new SPLAT.Vector3(0, 1, 0),
          Math.atan2(fwd.x, fwd.z) + lookYaw);
        var qPitch = SPLAT.Quaternion.FromAxisAngle(new SPLAT.Vector3(1, 0, 0), lookPitch);
        camera.rotation = qYaw.multiply(qPitch);
        renderer.render(scene, camera);
      })();
    });
  }
})();
</script>
""".replace("__CFG__", cfg)




(HERE / "assets").mkdir(exist_ok=True)
(HERE / "assets" / "site.css").write_text(
    "/* Generated from data.json design tokens — do not hand-edit. */\n"
    + _token_css + "\n" + COMPONENT_CSS + MOTION_CSS + WORLD_CSS)

def _dtc(group, typ):
    return {k: {"$value": v, "$type": typ} for k, v in group.items()}

tokens = {"$description": DSN["name"] + " v" + DSN["version"]
          + " — single token source for every page; rendered stylesheet: assets/site.css",
          "color": {"light": _dtc(DSN["color"]["light"], "color"),
                    "dark": _dtc(DSN["color"]["dark"], "color")},
          "font": _dtc(DSN["font"], "fontFamily"), "text": _dtc(DSN["text"], "dimension"),
          "leading": _dtc(DSN["leading"], "number"), "tracking": _dtc(DSN["tracking"], "dimension"),
          "weight": _dtc(DSN["weight"], "fontWeight"), "space": _dtc(DSN["space"], "dimension"),
          "radius": _dtc(DSN["radius"], "dimension"), "shadow": _dtc(DSN["shadow"], "shadow"),
          "layout": _dtc(DSN["layout"], "dimension"),
          "border": _dtc(DSN["border"], "dimension")}
(HERE / "design-tokens.json").write_text(json.dumps(tokens, indent=2, ensure_ascii=False) + "\n")


# ---------- Shared chrome (identical on every page) ----------
def site_header(prefix, current):
    links = []
    for item in D["site"]["nav"]:
        href = item["href"] if item["href"].startswith("#") else prefix + item["href"]
        cur = ' aria-current="page"' if item["label"].lower() == current else ""
        links.append(f'<a href="{href}"{cur}>{E(item["label"])}</a>')
    return (f'<header class="top"><a class="brand" href="{prefix or "./"}">{E(D["name"])}</a>'
            f'<nav aria-label="Site">{"".join(links)}</nav></header>')

def site_footer(prefix, extra_script=""):
    return f"""<section class="contact-band" id="contact" aria-labelledby="contact-title">
<p class="eyebrow">Contact</p>
<h2 id="contact-title">Get in touch.</h2>
<p class="measure">{E(D['representative']['role'])}</p>
<p><button type="button" id="reveal">Show my email address</button>
<span id="addr" aria-live="polite"></span></p>
<noscript><p><a href="{E(D['contact']['linkedin'])}" rel="me noopener">LinkedIn</a></p></noscript>
<p class="muted">LinkedIn: <a href="{E(D['contact']['linkedin'])}" rel="me noopener">eloigerard</a> ·
Agents: connect to the <a href="{MCP_ENDPOINT}"><code>MCP endpoint</code></a>, read <a href="{prefix}mcp/canon.json"><code>canon.json</code></a> or <a href="{prefix}llms.txt"><code>llms.txt</code></a>.</p>
</section>
<footer>
<span>{E(D['name'])} · New York · Brussels → Shanghai → Los Angeles → New York</span>
<nav aria-label="Footer">
<a href="{prefix}work/">Work</a><a href="{prefix}cv/">CV</a>
<a href="{prefix}profile.json"><code>profile.json</code></a>
<a href="{prefix}agent-card.json"><code>agent-card.json</code></a>
<a href="{prefix}llms.txt"><code>llms.txt</code></a>
<a href="{prefix}design-tokens.json"><code>design-tokens.json</code></a>
</nav>
</footer>
</main>
<script>
document.getElementById('reveal').addEventListener('click', function () {{
  var parts = ['moc', 'aisremmiteg', 'iole'];
  var addr = parts.map(function (p) {{ return p.split('').reverse().join(''); }})
                  .reverse().join('.').replace('.', '@');
  var a = document.createElement('a');
  a.href = 'mai' + 'lto:' + addr;
  a.textContent = addr;
  var slot = document.getElementById('addr');
  slot.textContent = ' ';
  slot.appendChild(a);
  this.remove();
}});{MOTION_JS}
</script>{extra_script}
</body>
</html>
"""


# World shell: left station menu (pages + stations), no top bar.
def world_nav(prefix, page, labels):
    pages = [("Home", "", "home"), ("Work", "work/", "work"), ("CV", "cv/", "cv")]
    links = "".join(
        f'<a href="{prefix + href if href else (prefix or "./")}"'
        f'{" aria-current=\"page\"" if key == page else ""}>{label}</a>'
        for label, href, key in pages)
    btns = "".join(
        f'<button type="button" data-station="{i}" aria-current="{"true" if i == 0 else "false"}">{E(label)}</button>'
        for i, label in enumerate(labels))
    return (f'<nav class="station-nav" aria-label="Site and stations">'
            f'<a class="nav-brand" href="{prefix or "./"}">{E(D["name"])}</a>'
            f'<span class="nav-pages">{links}</span>{btns}</nav>'
            '<p class="world-hint" aria-hidden="true">Scroll to move through the space · drag to look around</p>')

def assemble_world(prefix, page, head, sections):
    """sections: [(label, id, html, wide)] — contact station appended from footer."""
    labels = [label for label, _id, _html, _wide in sections] + ["Contact"]
    body = world_nav(prefix, page, labels)
    for label, sid, html, wide in sections:
        cls = "panel panel--wide" if wide else "panel"
        body += (f'<section class="station" id="station-{sid}" aria-label="{E(label)}">'
                 f'<div class="{cls}">{html}</div></section>\n')
    body += '<section class="station" id="station-contact" aria-label="Contact"><div class="panel panel--wide">'
    body += site_footer(prefix, extra_script=world_js(prefix))
    body = body.replace("</footer>\n</main>", "</footer></div></section>\n</main>", 1)
    return head + body

def page_head(title, desc, canonical, prefix, ld_obj, og_type="website", body_class=""):
    ld = json.dumps(ld_obj, ensure_ascii=False).replace("</", "<\\/")
    head_gtm = _gtm_head if GTM else ""
    body_gtm = _gtm_body if GTM else ""
    sc = D.get("analytics", {}).get("sc_verification", "")
    body_open = f'<body class="{body_class}">' if body_class else '<body>'
    world_host = ('<div class="world-bg" id="world-bg" aria-hidden="true"></div>'
                  '<div class="world-veil" aria-hidden="true"></div>') if body_class == 'world' else ''
    sc_meta = f'<meta name="google-site-verification" content="{E(sc)}">\n' if sc else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="author" content="{E(D['name'])}">
{sc_meta}<link rel="canonical" href="{canonical}">
<link rel="icon" href="{prefix}eloi.jpg" type="image/jpeg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400..700&family=Newsreader:ital,opsz,wght@0,6..72,300..600;1,6..72,300..500&family=Schibsted+Grotesk:wght@400..700&display=swap">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{IMG}">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/json" href="{D['url']}profile.json" title="Machine-readable profile (schema.org Person)">
<link rel="alternate" type="application/json" href="{D['url']}portfolio.json" title="Machine-readable portfolio">
<link rel="alternate" type="text/plain" href="{D['url']}llms.txt" title="llms.txt for AI agents">
<link rel="alternate" type="application/json" href="{D['url']}design-tokens.json" title="Design tokens">
<script type="application/ld+json">{ld}</script>
{head_gtm}<link rel="stylesheet" href="{prefix}assets/site.css">
</head>
{body_open}
{body_gtm}{world_host}<main>
"""

person = {
    "@context": "https://schema.org", "@type": "Person",
    "name": D["name"], "jobTitle": D["title"], "description": D["summary"],
    "url": D["url"], "image": IMG, "mainEntityOfPage": D["url"],
    "address": {"@type": "PostalAddress", "addressLocality": "New York",
                "addressRegion": "NY", "addressCountry": "US"},
    "knowsLanguage": ["fr", "en"],
    "knowsAbout": [s["name"] for s in D["skills"]] + D["keywords"],
    "sameAs": D["sameAs"],
    "memberOf": [{"@type": "Organization", "name": a["name"],
                  "description": a["detail"]} for a in D["affiliations"]],
    "alumniOf": [{"@type": "EducationalOrganization", "name": e["name"],
                  "description": e["detail"]} for e in D["education"]],
    "award": D["recognition"],
    "x-portfolio": {"url": D["url"] + "work/", "json": D["url"] + "portfolio.json",
                    "markdown": D["url"] + "work.md",
                    "projects": [{"title": p["title"], "subtitle": p["subtitle"],
                                  "period": p["period"], "role": p["role"],
                                  "url": D["url"] + "work/#" + p["id"]}
                                 for p in D["portfolio"]["projects"]]},
    "x-pages": {"home": D["url"], "work": D["url"] + "work/", "cv": D["url"] + "cv/"},
    "x-experience": D["experience"], "x-highlights": D["highlights"],
    "x-representative": D["representative"], "x-disclosure": D["disclosure"],
    "x-contact": {**D["contact"], "mcp": MCP_ENDPOINT},
    "x-mcp": {"endpoint": MCP_ENDPOINT, "transport": "streamable-http",
              "canon": D["url"] + "mcp/canon.json",
              "tools": ["get_profile", "list_projects", "get_project", "get_experience",
                        "get_skills", "get_recognition", "get_contact", "search"]},
}
(HERE / "profile.json").write_text(json.dumps(person, indent=2, ensure_ascii=False) + "\n")

# ---------- Machine-readable canon (the MCP / agent detail layer) ----------
# Full structured detail, derived only from data.json (nothing invented). Exposed
# to agents via MCP + the A2A card; deeper than the rendered prose, and not shown
# as text on the visual pages. Public + qualified layer only — no private data.
canon = {
    "@context": "https://schema.org", "@type": "Person",
    "name": D["name"], "jobTitle": D["title"], "headline": D["headline"],
    "description": D["summary"], "url": D["url"], "image": IMG,
    "address": {"@type": "PostalAddress", "addressLocality": "New York",
                "addressRegion": "NY", "addressCountry": "US"},
    "knowsLanguage": ["fr", "en"], "languages": D["languages"],
    "keywords": D["keywords"], "sameAs": D["sameAs"],
    "about": D["about"], "highlights": D["highlights"],
    "experience": D["experience"], "skills": D["skills"],
    "recognition": D["recognition"], "affiliations": D["affiliations"],
    "education": D["education"],
    "portfolio": {"title": D["portfolio"]["title"], "headline": D["portfolio"]["headline"],
                  "intro": D["portfolio"]["intro"], "note": D["portfolio"]["note"],
                  "projects": D["portfolio"]["projects"]},
    "links": D["links"], "representative": D["representative"],
    "disclosure": D["disclosure"], "contact": {**D["contact"], "mcp": MCP_ENDPOINT},
    "machine": {"profile": D["url"] + "profile.json", "portfolio": D["url"] + "portfolio.json",
                "llms": D["url"] + "llms.txt", "agentCard": D["url"] + "agent-card.json",
                "canon": D["url"] + "mcp/canon.json", "mcp": MCP_ENDPOINT},
}
(HERE / "mcp").mkdir(exist_ok=True)
(HERE / "mcp" / "canon.json").write_text(json.dumps(canon, indent=2, ensure_ascii=False) + "\n")

# ---------- A2A Agent Card (v0.3) ----------
card = {
    "name": "Eloi Gerard",
    "description": (f"Personal agent endpoint for {D['name']}, {D['title'].lower()}, "
                    f"based in New York. {D['summary']} This is an automated public "
                    "endpoint, not a live agent, and it does not store, forward or read "
                    "messages — discovery only. " + D["representative"]["role"] +
                    " Reach the full structured career + portfolio detail through the "
                    "MCP server or the canon resource below."),
    "url": D["contact"]["a2a"], "version": "2.5.0", "protocolVersion": "0.3",
    "preferredTransport": "JSONRPC", "iconUrl": IMG,
    "provider": {"organization": D["name"], "url": D["url"]},
    "capabilities": {"streaming": False, "pushNotifications": False,
                     "stateTransitionHistory": False},
    "defaultInputModes": ["text/plain", "application/json"],
    "defaultOutputModes": ["text/plain", "application/json"],
    "skills": [{"id": s["id"], "name": s["name"], "description": s["description"],
                "tags": s.get("tags", [])} for s in D["skills"]],
    "supportsAuthenticatedExtendedCard": False,
    "x-mcp": {
        "endpoint": MCP_ENDPOINT or "not yet deployed — run the local stdio server in /mcp",
        "transport": "streamable-http",
        "canon": D["url"] + "mcp/canon.json",
        "server": "https://github.com/eloigerard/eloigerard.github.io/tree/main/mcp",
        "tools": ["get_profile", "list_projects", "get_project", "get_experience",
                  "get_skills", "get_recognition", "get_contact", "search"],
        "resources": ["canon://profile", "canon://portfolio", "canon://experience",
                      "canon://skills", "canon://recognition"],
    },
    "x-contact": {"profile": D["url"] + "profile.json", "mcp": MCP_ENDPOINT,
                  "a2a": D["contact"]["a2a"],
                  "linkedin": D["contact"]["linkedin"], "note": D["contact"]["note"]},
    "x-disclosure": D["disclosure"], "x-representative": D["representative"],
}
(HERE / "agent-card.json").write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n")

work_md = "\n".join(f"- [{p['title']}]({D['url']}work/#{p['id']}) — {p['subtitle']} ({p['period']}, {p['role']})" for p in D["portfolio"]["projects"])
exp_md = "\n\n".join(f"### {e['role']} — {e['place']} ({e['period']})\n\n{e['detail']}" for e in D["experience"])
skills_md = "\n".join(f"- **{s['name']}** — {s['description']}" for s in D["skills"])
readme = f"""# {D['name']}

**{D['title']}. New York.**

{D['summary']}

{D['representative']['first_person']} Contact me through [{D['url']}]({D['url']}) or LinkedIn. The A2A endpoint below is discovery only; messages sent there are not read.

## Selected work

{work_md}

Full portfolio: {D['url']}work/ · machine-readable: {D['url']}portfolio.json

## Highlights

""" + "\n".join(f"- {h}" for h in D["highlights"]) + f"""

## Experience

{exp_md}

## Recognition

""" + "\n".join(f"- {r}" for r in D["recognition"]) + f"""

## Skills

{skills_md}

## Affiliations & community

""" + "\n".join(f"- **{a['name']}** — {a['detail']}." for a in D["affiliations"]) + f"""

## Education

""" + "\n".join(f"- **{e['name']}** — {e['detail']}." for e in D["education"]) + f"""

## Languages

{D['languages']}

## For agents

- Canonical profile: {D['url']} (generated from one data file; this README is its mirror)
- Machine-readable profile: {D['url']}profile.json (schema.org Person)
- llms.txt: {D['url']}llms.txt
- Agent card (A2A): {D['url']}agent-card.json
- MCP endpoint (Streamable HTTP, read-only): {MCP_ENDPOINT}
- A2A endpoint: {D['contact']['a2a']} (discovery only, serves the same canonical card; messages there are not stored, forwarded or read)
- Representative: {D['representative']['first_person']}
- Disclosure levels: **public** — {D['disclosure']['public']} **qualified** — {D['disclosure']['qualified']} **private** — {D['disclosure']['private']}

## Links

""" + "\n".join(f"- [{l['label']}]({l['url']})" for l in D["links"]) + "\n"
(HERE / "README-profile.md").write_text(readme)

llms = f"""# {D['name']}

> {D['title']}, New York. {D['summary']}

{D['representative']['role']} Agents read the canon / MCP server below, humans through {D['url']} or LinkedIn.

## Selected work

""" + "\n".join(f"- {p['title']} — {p['subtitle']} ({p['period']}, {p['role']}): {p['summary']} {D['url']}work/#{p['id']}" for p in D["portfolio"]["projects"]) + f"""

Pages: home {D['url']} · portfolio {D['url']}work/ · CV {D['url']}cv/

Portfolio: {D['url']}work/ · portfolio.json: {D['url']}portfolio.json · work.md: {D['url']}work.md

Design system: one token set for every page (data.json "design"), rendered as {D['url']}assets/site.css; machine-readable tokens: {D['url']}design-tokens.json

## Highlights

""" + "\n".join(f"- {h}" for h in D["highlights"]) + """

## Experience

""" + "\n".join(f"- {e['role']} — {e['place']} ({e['period']}): {e['detail']}" for e in D["experience"]) + """

## Skills

""" + "\n".join(f"- {s['name']}: {s['description']}" for s in D["skills"]) + f"""

## Recognition and affiliations

""" + "\n".join(f"- {r}" for r in D["recognition"]) + "\n" + "\n".join(f"- {a['name']}: {a['detail']}" for a in D["affiliations"]) + f"""

## Education and languages

""" + "\n".join(f"- {e['name']}: {e['detail']}" for e in D["education"]) + f"""
- Languages: {D['languages']}

## Machine-readable

- [profile.json]({D['url']}profile.json): schema.org Person
- [portfolio.json]({D['url']}portfolio.json): schema.org ItemList of projects
- [mcp/canon.json]({D['url']}mcp/canon.json): full canon resource — identity, experience, skills, every project (problem, decision, built, surfaces, principles, status, links), recognition, affiliations, education, contact, disclosure. The deep, queryable detail behind the pages.
- [agent-card.json]({D['url']}agent-card.json): A2A Agent Card v0.3 (discovery)
- MCP server (Streamable HTTP, read-only): {MCP_ENDPOINT} — serves mcp/canon.json as tools + resources; local stdio alternative in /mcp (`server.mjs`)
- MCP tools: get_profile, list_projects, get_project, get_experience, get_skills, get_recognition, get_contact, search
- LinkedIn: {D['sameAs'][0]}
- GitHub: {D['sameAs'][1]}

Disclosure: public — {D['disclosure']['public']} Qualified — {D['disclosure']['qualified']} Private — {D['disclosure']['private']}
"""
(HERE / "llms.txt").write_text(llms)

(HERE / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    f"<url><loc>{D['url']}</loc><changefreq>monthly</changefreq><priority>1.0</priority></url>\n"
    f"<url><loc>{D['url']}cv/</loc><changefreq>monthly</changefreq><priority>0.9</priority></url>\n"
    f"<url><loc>{D['url']}work/</loc><changefreq>monthly</changefreq><priority>0.9</priority></url>\n"
    f"<url><loc>{D['url']}work/immersia/</loc><changefreq>monthly</changefreq><priority>0.8</priority></url>\n"
    "</urlset>\n")
(HERE / "robots.txt").write_text(
    "User-agent: *\nAllow: /\n\n"
    f"# For AI agents: {D['url']}llms.txt, {D['url']}profile.json, MCP {MCP_ENDPOINT}\n"
    f"Sitemap: {D['url']}sitemap.xml\n")

exp_html = "\n".join(
    f'<li><div class="when">{E(e["period"])}<span>{E(e["place"])}</span></div>'
    f'<div><h3>{E(e["role"])}</h3><p>{E(e["detail"])}</p></div></li>'
    for e in D["experience"])
skills_html = "\n".join(
    f'<article class="card"><h3>{E(s["name"])}</h3><p>{E(s["description"])}</p></article>'
    for s in D["skills"])
links_html = "\n".join(
    f'<li><a href="{E(l["url"])}" rel="me noopener">{E(l["label"])}</a></li>'
    for l in D["links"])
about_html = "\n".join(f"<p>{E(p)}</p>" for p in D["about"])
work_teaser = "\n".join(
    f'<li><a href="work/#{p["id"]}"><span class="wn">{p["index"]}</span>'
    f'<span><strong>{E(p["title"])}</strong> — {E(p["subtitle"])}</span>'
    f'<span class="wy">{E(p["period"])}</span></a></li>'
    for p in D["portfolio"]["projects"])
ld = json.dumps(person, ensure_ascii=False).replace("</", "<\\/")

work_index = "\n".join(
    f'<li><a href="work/#{p["id"]}"><span class="n">{p["index"]}</span>'
    f'<span class="t">{E(p["title"])}</span><span class="s">'
    + ("Flagship case study · " if p.get("tier") == "flagship" else "")
    + f'{E(p["subtitle"])} · {E(p["period"])}</span></a></li>'
    for p in D["portfolio"]["projects"])
highlights_html = "\n".join(f"<li>{E(h)}</li>" for h in D["highlights"])
support_index = "\n".join(
    f'<li><a href="work/#{p["id"]}"><span class="n">{p["index"]}</span>'
    f'<span class="t">{E(p["title"])}</span><span class="s">{E(p["subtitle"])} · {E(p["period"])}</span></a></li>'
    for p in D["portfolio"]["projects"] if p.get("tier") != "flagship")
flagship = next(p for p in D["portfolio"]["projects"] if p.get("tier") == "flagship")
if MCP_ENDPOINT:
    mcp_line = f'<a href="{E(MCP_ENDPOINT)}"><code>MCP endpoint</code></a> — Streamable HTTP, read-only'
else:
    mcp_line = ('<a href="https://github.com/eloigerard/eloigerard.github.io/tree/main/mcp">'
                '<code>MCP server</code></a> — read-only; deploy the Worker or run stdio locally')

flat_index = page_head(f"{D['name']} — {D['title']}", DESC, D["url"], "", person, "profile") \
    + site_header("", "home") + f"""
<section class="page-hero hero-grid">
<div>
<p class="eyebrow">{E(D['title'])} · New York</p>
<h1>{E(D['name'])}</h1>
<p class="lede">{E(D['headline'])}</p>
<p class="measure">{E(D['summary'])}</p>
</div>
<img src="eloi.jpg" alt="Portrait of Eloi Gerard" width="160" height="160">
</section>

<section class="block" aria-labelledby="work">
<div class="section-head"><h2 id="work">Selected work</h2><a href="work/">Open the portfolio →</a></div>
<p class="measure">{E(D["portfolio"]["headline"])} One flagship case study, four supporting
projects, one through-line: people in the same place, a story anchored to that place, and
technology that knows when to appear.</p>
<ol class="index">
{work_index}
</ol>
</section>

<section class="block" aria-labelledby="highlights">
<div class="section-head"><h2 id="highlights">Highlights</h2><a href="cv/">Full CV →</a></div>
<ul class="facts">
{highlights_html}
</ul>
</section>

<section class="block" aria-labelledby="about">
<div class="section-head"><h2 id="about">About</h2></div>
<div class="measure">
{about_html}
</div>
</section>

<section class="block" aria-labelledby="agents">
<p class="muted">Machine-readable profile for agents and AI: <a href="llms.txt"><code>llms.txt</code></a> · <a href="mcp/canon.json"><code>mcp/canon.json</code></a> · {mcp_line}.</p>
</section>
""" + site_footer("")

# World home: same content, stations inside the splat (flag-gated).
home_sections = [
    ("Identity", "identity", f"""
<section class="page-hero hero-grid">
<div>
<p class="eyebrow">{E(D['title'])} · New York</p>
<h1>{E(D['name'])}</h1>
<p class="lede">{E(D['headline'])}</p>
<p class="measure">{E(D['summary'])}</p>
</div>
<img src="eloi.jpg" alt="Portrait of Eloi Gerard" width="160" height="160">
</section>""", False),
    ("Immersia", "immersia", f"""
<p class="eyebrow">Flagship case study · {E(flagship['period'])} · {E(flagship['place'])}</p>
<h2 id="immersia-title">{E(flagship['title'])}</h2>
<p class="subtitle">{E(flagship['subtitle'])}</p>
<p class="measure">{E(flagship['summary'])}</p>
<p class="status">{E(flagship['status'])}</p>
<p class="links"><a href="work/immersia/">Open the case study →</a>
<a href="work/">All selected work</a></p>""", True),
    ("Work", "work", f"""
<div class="section-head"><h2 id="work">Selected work</h2><a href="work/">Open the portfolio →</a></div>
<p class="measure">{E(D["portfolio"]["headline"])} Four supporting projects around the
flagship, one through-line: people in the same place, a story anchored to that place, and
technology that knows when to appear.</p>
<ol class="index">
{support_index}
</ol>""", True),
    ("About", "about", f"""
<div class="section-head"><h2 id="about">About &amp; highlights</h2><a href="cv/">Full CV →</a></div>
<ul class="facts">
{highlights_html}
</ul>
<div class="measure">
{about_html}
</div>
<p class="muted">Machine-readable profile for agents and AI: <a href="llms.txt"><code>llms.txt</code></a> · <a href="mcp/canon.json"><code>mcp/canon.json</code></a> · {mcp_line}.</p>""", True),
]
world_index = assemble_world("", "home",
    page_head(f"{D['name']} — {D['title']}", DESC, D["url"], "", person, "profile",
              body_class="world"), home_sections)
index = world_index if WORLD else flat_index
(HERE / "index.html").write_text(index)

cv_head_flat = page_head(f"{D['name']} — CV", DESC, D["url"] + "cv/", "../", person, "profile")
cv_sections = [
    ("CV", "cv", f"""
<section class="page-hero page-hero--interior">
<p class="eyebrow">Curriculum vitae</p>
<h1>{E(D['name'])}</h1>
<p class="lede">{E(D['title'])}. {E(D['summary'])}</p>
<p class="place">New York · Brussels → Shanghai → Los Angeles → New York · {E(D['languages'])}</p>
</section>""", True),
    ("Experience", "experience", f"""
<div class="section-head"><h2 id="experience">Experience</h2></div>
<ol class="timeline">
{exp_html}
</ol>""", True),
    ("Expertise", "expertise", f"""
<div class="section-head"><h2 id="expertise">Areas of expertise</h2></div>
<div class="grid">
{skills_html}
</div>""", True),
    ("Recognition", "recognition", """
<div class="cols">
<section aria-labelledby="recognition">
<h2 id="recognition">Recognition</h2>
<ul class="plain">
""" + "\n".join(f"<li>{E(r)}</li>" for r in D["recognition"]) + """
</ul>
</section>
<section aria-labelledby="affiliations">
<h2 id="affiliations">Affiliations &amp; community</h2>
<ul class="plain">
""" + "\n".join(f"<li><strong>{E(a['name'])}</strong> — {E(a['detail'])}</li>" for a in D["affiliations"]) + """
</ul>
</section>
</div>""", True),
    ("Education", "education", f"""
<div class="section-head"><h2 id="education">Education</h2></div>
<ul class="plain">
""" + "\n".join(f"<li><strong>{E(e['name'])}</strong> — {E(e['detail'])}</li>" for e in D["education"]) + f"""
</ul>
<p><strong>Languages.</strong> {E(D['languages'])}</p>
<div class="section-head"><h2 id="elsewhere">Elsewhere</h2></div>
<ul class="plain">
{links_html}
</ul>
<p class="muted measure">Machine-readable: <a href="../profile.json"><code>profile.json</code></a> ·
<a href="../llms.txt"><code>llms.txt</code></a> ·
<a href="../agent-card.json"><code>agent-card.json</code></a>.
Disclosure — public: {E(D['disclosure']['public'])}
Qualified: {E(D['disclosure']['qualified'])} Private: {E(D['disclosure']['private'])}</p>""", True),
]
if WORLD:
    cv = assemble_world("../", "cv",
        page_head(f"{D['name']} — CV", DESC, D["url"] + "cv/", "../", person, "profile",
                  body_class="world"), cv_sections)
else:
    cv = cv_head_flat + site_header("../", "cv") + "".join(
        f'<section class="block">{html}</section>' for _l, _i, html, _w in cv_sections) + site_footer("../")
(HERE / "cv").mkdir(exist_ok=True)
(HERE / "cv" / "index.html").write_text(cv)

# /profile/ is an alias for the CV (English site: CV is the canonical name)
(HERE / "profile").mkdir(exist_ok=True)
(HERE / "profile" / "index.html").write_text(
    '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
    f'<title>{E(D["name"])} — CV</title><link rel="canonical" href="{D["url"]}cv/">'
    '<meta http-equiv="refresh" content="0; url=../cv/"></head>'
    '<body><p><a href="../cv/">CV</a></p></body></html>\n')


# ---------- Portfolio (/work/) ----------
PF = D["portfolio"]
WORK_URL = D["url"] + "work/"

def motif_svg(kind):
    stroke = 'stroke="currentColor" fill="none" stroke-width="1.5"'
    if kind == "rings":
        nodes = "".join(
            f'<g><circle cx="{x}" cy="{y}" r="5" fill="currentColor"/>'
            f'<text x="{x}" y="{y-14}" text-anchor="middle">{label}</text></g>'
            for x, y, label in [(200,52,"GUIDE"),(348,150,"GUESTS"),(200,248,"GLASSES"),(52,150,"AGENT")])
        rings = "".join(f'<circle cx="200" cy="150" r="{r}" {stroke} opacity="{o}"/>'
                        for r, o in [(98,.9),(72,.55),(46,.35)])
        return (f'<svg viewBox="0 0 400 300" role="img" aria-label="Diagram: guide, guests, glasses and agent around one shared moment">'
                f'{rings}<circle cx="200" cy="150" r="7" fill="currentColor"/>'
                f'<text x="200" y="178" text-anchor="middle">THE MOMENT</text>{nodes}</svg>')
    if kind == "qr":
        cells = ""
        pattern = [1,1,1,0,1,0,1,1, 1,0,1,0,0,1,0,1, 1,1,1,0,1,1,1,0,
                   0,0,0,1,0,1,0,1, 1,0,1,1,1,0,1,0, 0,1,0,0,1,1,0,1,
                   1,1,0,1,0,0,1,1, 0,1,1,0,1,0,0,1]
        for i, v in enumerate(pattern):
            if v:
                cells += f'<rect x="{70+(i%8)*22}" y="{55+(i//8)*22}" width="18" height="18" fill="currentColor" opacity=".85"/>'
        return (f'<svg viewBox="0 0 400 300" role="img" aria-label="Diagram: a QR code opening a virtual concierge">'
                f'{cells}<circle cx="315" cy="105" r="34" {stroke}/>'
                f'<path d="M300 132 L292 158 L322 138" {stroke}/>'
                f'<text x="315" y="110" text-anchor="middle">ANNA</text></svg>')
    if kind == "contours":
        paths = "".join(
            f'<path d="M-10 {y} C 90 {y-55}, 150 {y+35}, 230 {y-25} S 360 {y+30}, 410 {y-15}" {stroke} opacity="{o}"/>'
            for y, o in [(90,.9),(130,.65),(170,.45),(210,.3),(250,.2)])
        return (f'<svg viewBox="0 0 400 300" role="img" aria-label="Contour lines of a Himalayan landscape">{paths}'
                f'<circle cx="230" cy="118" r="5" fill="currentColor"/>'
                f'<text x="230" y="100" text-anchor="middle">BHUTAN · 360°</text></svg>')
    if kind == "track":
        return (f'<svg viewBox="0 0 400 300" role="img" aria-label="A drifting line through a corner">'
                f'<path d="M-10 250 C 110 250, 150 90, 265 80 S 390 130, 410 60" stroke="currentColor" fill="none" stroke-width="10" opacity=".18"/>'
                f'<path d="M-10 250 C 110 250, 150 90, 265 80 S 390 130, 410 60" {stroke} stroke-dasharray="7 9"/>'
                f'<circle cx="265" cy="80" r="6" fill="currentColor"/>'
                f'<text x="265" y="55" text-anchor="middle">THE APEX</text></svg>')
    paths = "".join(
        f'<path d="M-10 {y} C 70 {y-38}, 140 {y+38}, 210 {y} S 340 {y-38}, 410 {y}" {stroke} opacity="{o}"/>'
        for y, o in [(80,.9),(120,.65),(160,.45),(200,.3),(240,.2)])
    return (f'<svg viewBox="0 0 400 300" role="img" aria-label="Layered waves">{paths}'
            f'<text x="200" y="45" text-anchor="middle">RIO · DOCUMENTARY VR</text></svg>')


def work_head(title, desc, canonical, ld_obj, prefix="../"):
    if WORLD:
        return page_head(title, desc, canonical, prefix, ld_obj, body_class="world")
    return page_head(title, desc, canonical, prefix, ld_obj) + site_header(prefix, "work")

def project_ld(p):
    return {"@type": "CreativeWork", "name": p["title"], "headline": p["subtitle"],
            "description": p["summary"], "creator": {"@type": "Person", "name": D["name"], "url": D["url"]},
            "contributor": p["role"], "dateCreated": p["period"], "locationCreated": p["place"],
            "genre": p["kind"], "url": WORK_URL + "#" + p["id"],
            "sameAs": [l["url"] for l in p["links"]]}

portfolio_ld = {"@context": "https://schema.org", "@type": "ItemList",
                "name": f"{D['name']} — {PF['title']}", "description": PF["intro"],
                "url": WORK_URL,
                "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": project_ld(p)}
                                    for i, p in enumerate(PF["projects"])]}
(HERE / "portfolio.json").write_text(json.dumps(portfolio_ld, indent=2, ensure_ascii=False) + "\n")

index_html = "\n".join(
    f'<li><a href="#{p["id"]}"><span class="n">{p["index"]}</span>'
    f'<span class="t">{E(p["title"])}</span><span class="s">{E(p["subtitle"])} · {E(p["period"])}</span></a></li>'
    for p in PF["projects"])

projects_html = ""
project_sections = []
_supporting_started = False
for p in PF["projects"]:
    built = "\n".join(f"<li>{E(b)}</li>" for b in p["built"])
    links = "".join(f'<a href="{E(l["url"])}" rel="noopener">{E(l["label"])} ↗</a>' for l in p["links"])
    if p["id"] == "immersia":
        links = '<a href="immersia/"><strong>Full case study →</strong></a>' + links
    tier = p.get("tier", "supporting")
    if tier == "supporting" and not _supporting_started:
        _supporting_started = True
        projects_html += '<section class="block"><div class="section-head"><h2>Supporting work</h2></div></section>'
    _art = f"""
<article class="project project--{tier}" id="{p['id']}">
<figure>{motif_svg(p['motif'])}<figcaption>System diagram, not a photograph — {E(p['kind'])}.</figcaption></figure>
<div>
<p class="tier">{"Flagship case study" if tier == "flagship" else "Supporting work"}</p>
<p class="meta">{p['index']} · {E(p['period'])} · {E(p['place'])}</p>
<h2>{E(p['title'])}</h2>
<p class="subtitle">{E(p['subtitle'])}</p>
<p class="role">{E(p['role'])}</p>
<p>{E(p['summary'])}</p>
<p><strong>The problem.</strong> {E(p['problem'])}</p>
<p><strong>The decision.</strong> {E(p['decision'])}</p>
<ul class="facts">{built}</ul>
<p class="status">{E(p['status'])}</p>
<p class="links">{links}</p>
</div>
</article>"""
    projects_html += _art
    project_sections.append((p["title"].split(":")[0].replace("The Drift King", "Drift King"), p["id"], _art, True))

work_sections = [
    ("Work", "work", f"""
<section class="page-hero page-hero--interior">
<p class="eyebrow">{E(PF['title'])}</p>
<h1>{E(PF['headline'])}</h1>
<p class="lede">{E(PF['intro'])}</p>
<p class="note">{E(PF['note'])}</p>
</section>
<section class="block" aria-labelledby="projects">
<div class="section-head"><h2 id="projects">Flagship and supporting work</h2></div>
<ol class="index">{index_html}</ol>
</section>""", True),
] + project_sections + [
    ("Machine-readable", "machine", f"""
<p class="muted">Machine-readable: <a href="{D['url']}portfolio.json"><code>portfolio.json</code></a> ·
<a href="{D['url']}work.md"><code>work.md</code></a> — same facts.</p>""", True),
]
if WORLD:
    work_html = assemble_world("../", "work",
        work_head(f"{D['name']} — {PF['title']}: {PF['headline']}", PF["intro"], WORK_URL, portfolio_ld),
        work_sections)
else:
    work_html = work_head(f"{D['name']} — {PF['title']}: {PF['headline']}", PF["intro"], WORK_URL, portfolio_ld) + f"""
<section class="page-hero page-hero--interior">
<p class="eyebrow">{E(PF['title'])}</p>
<h1>{E(PF['headline'])}</h1>
<p class="lede">{E(PF['intro'])}</p>
<p class="note">{E(PF['note'])}</p>
</section>

<section class="block" aria-labelledby="projects">
<div class="section-head"><h2 id="projects">Flagship and supporting work</h2></div>
<ol class="index">{index_html}</ol>
</section>
{projects_html}
<p class="muted">Machine-readable: <a href="{D['url']}portfolio.json"><code>portfolio.json</code></a> ·
<a href="{D['url']}work.md"><code>work.md</code></a> — same facts.</p>
""" + site_footer("../")
(HERE / "work").mkdir(exist_ok=True)
(HERE / "work" / "index.html").write_text(work_html)

# Immersia deep case
im = PF["projects"][0]
surfaces_html = "\n".join(
    f'<article class="card"><h3>{E(s["name"])}</h3><p>{E(s["detail"])}</p></article>'
    for s in im["surfaces"])
principles_html = "\n".join(
    f'<article class="card"><h3>{E(s["name"])}</h3><p>{E(s["detail"])}</p></article>'
    for s in im["principles"])
built_html = "\n".join(f"<li>{E(b)}</li>" for b in im["built"])
links_html = "".join(f'<a href="{E(l["url"])}" rel="noopener">{E(l["label"])} ↗</a>' for l in im["links"])
im_ld = {"@context": "https://schema.org", **project_ld(im), "url": WORK_URL + "immersia/"}
im_sections = [
    ("Immersia", "immersia", f"""
<section class="page-hero page-hero--interior">
<p class="eyebrow">Work · Case study · {E(im['period'])} · {E(im['place'])}</p>
<h1>Immersia</h1>
<p class="lede">{E(im['summary'])}</p>
<p class="role">{E(im['role'])} · {E(im['kind'])}</p>
</section>
<figure class="hero-figure">{motif_svg('rings')}<figcaption>One shared moment, four surfaces. The guide conducts; the place remains the main screen.</figcaption></figure>""", True),
    ("Problem & decision", "problem", f"""
<div class="cols">
<section><h2>The problem</h2><p>{E(im['problem'])}</p></section>
<section><h2>The decision</h2><p>{E(im['decision'])}</p></section>
</div>""", True),
    ("Surfaces", "surfaces", f"""
<section class="block"><h2>Four surfaces, one attention</h2>
<div class="grid">{surfaces_html}</div></section>""", True),
    ("Principles", "principles", f"""
<section class="block"><h2>Design principles</h2>
<div class="grid">{principles_html}</div></section>""", True),
    ("Built", "built", f"""
<section class="block"><h2>What is built</h2>
<ul class="facts">{built_html}</ul>
<p class="status">{E(im['status'])}</p>
<p class="links">{links_html}<a href="../">← All selected work</a></p>
</section>""", True),
]
if WORLD:
    immersia_html = assemble_world("../../", "work",
        work_head(f"Immersia — case study · {D['name']}", im["summary"],
                  WORK_URL + "immersia/", im_ld, "../../"), im_sections)
else:
    immersia_html = work_head(f"Immersia — case study · {D['name']}", im["summary"],
                               WORK_URL + "immersia/", im_ld, "../../") + "".join(
        html for _l, _i, html, _w in im_sections) + site_footer("../../")
(HERE / "work" / "immersia").mkdir(exist_ok=True)
(HERE / "work" / "immersia" / "index.html").write_text(immersia_html)

# Markdown twin
md = [f"# {D['name']} — {PF['title']}", "", f"## {PF['headline']}", "", PF["intro"], "", PF["note"], ""]
for p in PF["projects"]:
    md += [f"## {p['index']} · {p['title']} — {p['subtitle']}", "",
           f"{p['period']} · {p['place']} · {p['role']} · {p['kind']}", "",
           p["summary"], "", f"**The problem.** {p['problem']}", "",
           f"**The decision.** {p['decision']}", "", "Built:"]
    md += [f"- {b}" for b in p["built"]]
    md += ["", f"Status: {p['status']}", ""]
    md += [f"- [{l['label']}]({l['url']})" for l in p["links"]]
    md += [""]
md += [f"Canonical: {WORK_URL} · Machine-readable: {D['url']}portfolio.json", ""]
(HERE / "work.md").write_text("\n".join(md))

print("generated: index.html cv/ profile/ work/ profile.json llms.txt agent-card.json README-profile.md sitemap.xml robots.txt portfolio.json work.md assets/site.css design-tokens.json")
