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
@media print{.top,.contact-band,footer{display:none}body{background:#fff;color:#000}
main{max-width:none;padding:0}h1{font-size:2.2rem}a{color:#000;text-decoration:none}
.page-hero::before{display:none}}
"""


# ---------- Motion layer (design-system driven, feature-detected, off by flag) ----------
# Every effect is gated by data.json "motion" AND by native feature detection
# (@supports / prefers-reduced-motion), so unsupported or reduced-motion browsers
# simply load the plain, fully-visible page. No library, no autoplay of audio.
MOTION = D.get("motion", {})
MCP = D.get("mcp", {})
MCP_ENDPOINT = MCP.get("endpoint", "")
SPLAT = D.get("splat", {})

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
if MOTION.get("spatial_audio"):
    _mcss += """
.ambient{display:inline-flex;align-items:center;gap:.4rem;font-family:var(--font-sans);
font-size:var(--text-caption);color:var(--color-muted);background:transparent;
border:var(--border-width) solid var(--color-line);border-radius:var(--radius-pill);
padding:.3rem .7rem;cursor:pointer}
.ambient::before{content:"";width:.55rem;height:.55rem;border-radius:var(--radius-round);
background:var(--color-line)}
.ambient:hover{color:var(--color-accent)}
.ambient[aria-pressed="true"]{color:var(--color-accent);border-color:var(--color-accent)}
.ambient[aria-pressed="true"]::before{background:var(--color-accent);animation:pulse 2.4s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:.4;transform:scale(.85)}50%{opacity:1;transform:scale(1.15)}}
@media(prefers-reduced-motion:reduce){.ambient[aria-pressed="true"]::before{animation:none}}
"""
MOTION_CSS = _mcss

MOTION_JS = """
(function(){
  var btn=document.getElementById('ambient'); if(!btn) return;
  var AC=window.AudioContext||window.webkitAudioContext; if(!AC) return;
  var ctx,master,on=false,nodes=[];
  function build(){
    ctx=new AC(); master=ctx.createGain(); master.gain.value=0.0001; master.connect(ctx.destination);
    var freqs=[110,164.81,220,277.18,329.63];
    freqs.forEach(function(f,i){
      var o=ctx.createOscillator(); o.type=(i%2?'sine':'triangle'); o.frequency.value=f;
      var lfo=ctx.createOscillator(); lfo.frequency.value=0.05+i*0.017;
      var lfoG=ctx.createGain(); lfoG.gain.value=0.04; lfo.connect(lfoG);
      var g=ctx.createGain(); g.gain.value=0.09; lfoG.connect(g.gain);
      var p=ctx.createPanner(); p.panningModel='HRTF'; p.distanceModel='inverse'; p.refDistance=1.5;
      var a=i/freqs.length*Math.PI*2; p.positionX.value=Math.cos(a)*2; p.positionZ.value=Math.sin(a)*2;
      o.connect(g); g.connect(p); p.connect(master); o.start(); lfo.start();
      nodes.push({p:p,a:a});
    });
  }
  function travel(){
    if(!on) return;
    var max=document.documentElement.scrollHeight-window.innerHeight;
    var t=max>0?(window.scrollY/max):0;
    nodes.forEach(function(n){ var a=n.a+t*Math.PI*2; n.p.positionX.value=Math.cos(a)*2; n.p.positionZ.value=Math.sin(a)*2; });
  }
  window.addEventListener('scroll',travel,{passive:true});
  btn.addEventListener('click',function(){
    if(!ctx) build();
    if(ctx.state==='suspended') ctx.resume();
    on=!on; btn.setAttribute('aria-pressed',String(on)); travel();
    var g=master.gain,t=ctx.currentTime; g.cancelScheduledValues(t);
    g.setValueAtTime(Math.max(g.value,0.0001),t); g.linearRampToValueAtTime(on?0.16:0.0001,t+(on?1.4:0.8));
  });
  document.addEventListener('visibilitychange',function(){ if(ctx){ if(document.hidden) ctx.suspend(); else if(on) ctx.resume(); }});
})();
"""

# ---------- Splat hero ("The Room") — spike, gated by data.json splat.enabled ----------
_g = SPLAT.get("grade", {})
_grade = ("filter:sepia(%s) saturate(%s) contrast(%s) brightness(%s);"
          % (_g.get("sepia", 0.25), _g.get("saturate", 0.9),
             _g.get("contrast", 1.05), _g.get("brightness", 0.97)))
SPLAT_CSS = """
.hero-room{position:relative;min-height:min(76vh,680px);overflow:hidden;margin-top:0;
padding:0;border:var(--border-width) solid var(--color-line);border-radius:var(--radius-panel);
background:radial-gradient(120% 90% at 70% 20%,color-mix(in oklab,var(--color-panel),var(--color-accent) 8%),var(--color-bg))}
.room-canvas{position:absolute;inset:0;z-index:0}
.room-canvas canvas{display:block;width:100%!important;height:100%!important;touch-action:none;__GRADE__}
.room-veil{position:absolute;inset:0;z-index:1;pointer-events:none;
background:radial-gradient(120% 120% at 50% 40%,transparent 55%,color-mix(in oklab,var(--color-bg),transparent 12%) 100%),
linear-gradient(90deg,color-mix(in oklab,var(--color-bg),transparent 22%) 0%,transparent 60%)}
.room-copy{position:relative;z-index:2;padding:var(--space-3xl) var(--space-2xl);max-width:var(--layout-measure)}
.room-copy h1{max-width:12ch}
.room-copy h1,.room-copy .lede{text-shadow:0 1px 16px color-mix(in oklab,var(--color-bg),transparent 22%),0 1px 3px color-mix(in oklab,var(--color-bg),transparent 40%)}
.room-hint{font-family:var(--font-sans);font-size:var(--text-caption);color:var(--color-muted);
letter-spacing:var(--tracking-meta);text-transform:uppercase;margin-top:var(--space-lg)}
.room-stations{position:absolute;inset:0;z-index:3;pointer-events:none}
.station{position:absolute;left:0;top:0;transform:translate(-50%,-50%);pointer-events:auto;
display:inline-flex;align-items:center;gap:.5rem;opacity:0;text-decoration:none;
font-family:var(--font-sans);font-size:var(--text-caption);color:var(--color-text);white-space:nowrap;
background:color-mix(in oklab,var(--color-surface),transparent 10%);
border:var(--border-width) solid var(--color-line);border-radius:var(--radius-pill);
padding:.34rem .72rem;box-shadow:var(--shadow-md);backdrop-filter:blur(6px);
transition:opacity .6s ease,color .2s ease,transform .2s ease}
.station::before{content:"";width:.5rem;height:.5rem;border-radius:var(--radius-round);
background:var(--color-accent);box-shadow:0 0 0 4px color-mix(in oklab,var(--color-accent),transparent 80%)}
.station .st-n{color:var(--color-accent);font-weight:var(--weight-bold)}
.station.on{opacity:1}
.station:hover{color:var(--color-accent);transform:translate(-50%,-50%) scale(1.07)}
.room-fallback{display:none}
.hero-room.room-failed{min-height:0;border:0;background:none;padding:var(--space-3xl) 0 var(--space-2xl)}
.hero-room.room-failed .room-canvas,.hero-room.room-failed .room-veil,
.hero-room.room-failed .room-stations,.hero-room.room-failed .room-copy{display:none}
.hero-room.room-failed .room-fallback{display:block}
@media(max-width:760px){.hero-room{min-height:min(64vh,520px)}.room-copy{padding:var(--space-2xl) var(--space-lg)}}
""".replace("__GRADE__", _grade if SPLAT.get("enabled") else "")

(HERE / "assets").mkdir(exist_ok=True)
(HERE / "assets" / "site.css").write_text(
    "/* Generated from data.json design tokens — do not hand-edit. */\n"
    + _token_css + "\n" + COMPONENT_CSS + MOTION_CSS + SPLAT_CSS)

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
    ambient = ('<button type="button" class="ambient" id="ambient" aria-pressed="false" '
               'title="Toggle ambient spatial sound">Ambient</button>'
               if MOTION.get("spatial_audio") else "")
    return (f'<header class="top"><a class="brand" href="{prefix or "./"}">{E(D["name"])}</a>'
            f'<nav aria-label="Site">{"".join(links)}{ambient}</nav></header>')

def site_footer(prefix):
    return f"""<section class="contact-band" id="contact" aria-labelledby="contact-title">
<p class="eyebrow">Contact</p>
<h2 id="contact-title">Work with me.</h2>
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
</script>
</body>
</html>
"""

def page_head(title, desc, canonical, prefix, ld_obj, og_type="website"):
    ld = json.dumps(ld_obj, ensure_ascii=False).replace("</", "<\\/")
    head_gtm = _gtm_head if GTM else ""
    body_gtm = _gtm_body if GTM else ""
    sc = D.get("analytics", {}).get("sc_verification", "")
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
<body>
{body_gtm}<main>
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
    f'<span class="t">{E(p["title"])}</span><span class="s">{E(p["subtitle"])} · {E(p["period"])}</span></a></li>'
    for p in D["portfolio"]["projects"])
highlights_html = "\n".join(f"<li>{E(h)}</li>" for h in D["highlights"])
if MCP_ENDPOINT:
    mcp_line = f'<a href="{E(MCP_ENDPOINT)}"><code>MCP endpoint</code></a> — Streamable HTTP, read-only'
else:
    mcp_line = ('<a href="https://github.com/eloigerard/eloigerard.github.io/tree/main/mcp">'
                '<code>MCP server</code></a> — read-only; deploy the Worker or run stdio locally')

def _default_hero():
    return f"""<section class="page-hero hero-grid">
<div>
<p class="eyebrow">{E(D['title'])} · New York</p>
<h1>{E(D['name'])}</h1>
<p class="lede">{E(D['headline'])}</p>
<p class="measure">{E(D['summary'])}</p>
</div>
<img src="eloi.jpg" alt="Portrait of Eloi Gerard" width="160" height="160">
</section>"""

_SPLAT_MODULE = """<script type="module">
import * as SPLAT from "__LIB__";
const sec=document.getElementById('hero-room');
const host=document.getElementById('room-canvas');
const wrap=document.getElementById('room-stations');
const hint=document.getElementById('room-hint');
const CFG=__CFG__;
const V=(x,y,z)=>new SPLAT.Vector3(x,y,z);
function fail(){ if(sec) sec.classList.add('room-failed'); }
let okgl=false; try{ const c=document.createElement('canvas'); okgl=!!(window.WebGL2RenderingContext && c.getContext('webgl2')); }catch(e){ okgl=false; }
if(!okgl){ fail(); } else { boot(); }
async function boot(){
  let renderer,scene,camera,controls,splat;
  try{
    renderer=new SPLAT.WebGLRenderer();
    host.appendChild(renderer.canvas);
    scene=new SPLAT.Scene();
    camera=new SPLAT.Camera();
  }catch(e){ fail(); return; }
  function size(){ const r=host.getBoundingClientRect(); if(r.width&&r.height){ renderer.setSize(r.width,r.height); camera.data.setSize(r.width,r.height);} }
  size(); addEventListener('resize',size);
  if(hint) hint.textContent='Loading the room…';
  try{ splat=await SPLAT.Loader.LoadAsync(CFG.url,scene,function(p){ if(hint) hint.textContent='Loading the room… '+Math.round(p*100)+'%'; }); }
  catch(e){ fail(); return; }
  let center,half;
  try{ const b=splat.bounds; center=b.center(); const sz=b.size(); half=V(Math.abs(sz.x)/2,Math.abs(sz.y)/2,Math.abs(sz.z)/2); }
  catch(e){ center=V(0,0,0); half=V(3,1.5,3); }
  const ld=CFG.lookDir||[0.55,-0.04,1]; const f=V(ld[0],ld[1],ld[2]).normalize();
  const hd=Math.min(half.x,half.z); const frac=CFG.insideFrac||0.42;
  let camPos=center.clone().add(f.clone().multiply(-frac*hd));
  let tgt=center.clone().add(f.clone().multiply(frac*hd));
  if(CFG.camera && CFG.camera.position){ const p=CFG.camera.position; camPos=V(p[0],p[1],p[2]); }
  if(CFG.camera && CFG.camera.target){ const t=CFG.camera.target; tgt=V(t[0],t[1],t[2]); }
  camera.position=camPos;
  controls=new SPLAT.OrbitControls(camera,renderer.canvas);
  controls.setCameraTarget(tgt);
  if(hint) hint.textContent='Drag to look around · scroll to move in';
  const els=Array.prototype.slice.call(wrap.querySelectorAll('.station'));
  const UP=V(0,1,0);
  const anchors=CFG.anchors.map(a=>center.clone().add(V(a.ox*half.x,a.oy*half.y,a.oz*half.z)));
  function project(p){
    const pos=camera.position;
    const fwd=tgt.clone().subtract(pos).normalize();
    const rel=p.clone().subtract(pos);
    const zc=rel.dot(fwd);
    if(zc<=0.05) return null;
    const right=fwd.clone().cross(UP).normalize();
    const up=right.clone().cross(fwd).normalize();
    const xc=rel.dot(right), yc=rel.dot(up), d=camera.data;
    return { x:d.width/2+(xc/zc)*d.fx, y:d.height/2-(yc/zc)*d.fy };
  }
  function loop(){
    controls.update();
    renderer.render(scene,camera);
    const r=host.getBoundingClientRect();
    for(var i=0;i<els.length;i++){ const a=anchors[i]; if(!a) continue;
      const s=project(a);
      if(s && s.x>-60 && s.x<r.width+60 && s.y>-60 && s.y<r.height+60){ els[i].style.left=s.x+'px'; els[i].style.top=s.y+'px'; els[i].classList.add('on'); }
      else els[i].classList.remove('on');
    }
    requestAnimationFrame(loop);
  }
  requestAnimationFrame(loop);
}
</script>"""

def _room_hero():
    projects = D["portfolio"]["projects"]
    acfg = SPLAT.get("anchors", {})
    anchors = []
    for p in projects:
        o = acfg.get(p["id"]) or [0, 0, 0]
        anchors.append({"id": p["id"], "ox": o[0], "oy": o[1], "oz": o[2]})
    cfg = {"url": SPLAT["url"], "anchors": anchors,
           "lookDir": SPLAT.get("lookDir"), "insideFrac": SPLAT.get("insideFrac", 0.42)}
    if SPLAT.get("camera", {}).get("position"):
        cfg["camera"] = SPLAT["camera"]
    stations = "".join(
        f'<a class="station" href="work/#{p["id"]}" data-id="{p["id"]}" '
        f'aria-label="{E(p["title"])} — open case study">'
        f'<span class="st-n">{p["index"]}</span><span class="st-t">{E(p["title"])}</span></a>'
        for p in projects)
    module = (_SPLAT_MODULE
              .replace("__LIB__", SPLAT.get("lib", "https://esm.sh/gsplat@1.2.9"))
              .replace("__CFG__", json.dumps(cfg)))
    return f"""<section class="page-hero hero-room" id="hero-room">
<div class="room-canvas" id="room-canvas" aria-hidden="true"></div>
<div class="room-veil" aria-hidden="true"></div>
<div class="room-copy">
<p class="eyebrow">{E(D['title'])} · New York</p>
<h1>{E(D['name'])}</h1>
<p class="lede">{E(D['headline'])}</p>
<p class="room-hint" id="room-hint">Loading the room…</p>
</div>
<div class="room-stations" id="room-stations">{stations}</div>
<div class="room-fallback"><div class="hero-grid">
<div>
<p class="eyebrow">{E(D['title'])} · New York</p>
<h1>{E(D['name'])}</h1>
<p class="lede">{E(D['headline'])}</p>
<p class="measure">{E(D['summary'])}</p>
</div>
<img src="eloi.jpg" alt="Portrait of Eloi Gerard" width="160" height="160">
</div></div>
<noscript><style>.room-copy,.room-canvas,.room-veil,.room-stations{{display:none}}.room-fallback{{display:block}}</style></noscript>
{module}
</section>"""

home_hero = _room_hero() if SPLAT.get("enabled") else _default_hero()

index = page_head(f"{D['name']} — {D['title']}", DESC, D["url"], "", person, "profile") \
    + site_header("", "home") + f"""
{home_hero}

<section class="block" aria-labelledby="work">
<div class="section-head"><h2 id="work">Selected work</h2><a href="work/">Open the portfolio →</a></div>
<p class="measure">{E(D["portfolio"]["headline"])} Five projects, one through-line: people in the same
place, a story anchored to that place, and technology that knows when to appear.</p>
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
<div class="section-head"><h2 id="agents">For agents &amp; AI</h2></div>
<p class="measure">The full structured detail behind this site is machine-readable — the same facts,
deeper than these pages, served over MCP. Point your assistant here:</p>
<ul class="plain">
<li><a href="mcp/canon.json"><code>mcp/canon.json</code></a> — full canon resource (identity, experience, skills, every project, recognition)</li>
<li>{mcp_line}</li>
<li><a href="llms.txt"><code>llms.txt</code></a> — plain-text index for LLMs</li>
<li><a href="profile.json"><code>profile.json</code></a> · <a href="portfolio.json"><code>portfolio.json</code></a> — schema.org Person + ItemList</li>
<li><a href="agent-card.json"><code>agent-card.json</code></a> — A2A Agent Card (discovery)</li>
</ul>
</section>
""" + site_footer("")
(HERE / "index.html").write_text(index)

cv = page_head(f"{D['name']} — CV", DESC, D["url"] + "cv/", "../", person, "profile") \
    + site_header("../", "cv") + f"""
<section class="page-hero page-hero--interior">
<p class="eyebrow">Curriculum vitae</p>
<h1>{E(D['name'])}</h1>
<p class="lede">{E(D['title'])}. {E(D['summary'])}</p>
<p class="place">New York · Brussels → Shanghai → Los Angeles → New York · {E(D['languages'])}</p>
</section>

<section class="block" aria-labelledby="experience">
<div class="section-head"><h2 id="experience">Experience</h2></div>
<ol class="timeline">
{exp_html}
</ol>
</section>

<section class="block" aria-labelledby="expertise">
<div class="section-head"><h2 id="expertise">Areas of expertise</h2></div>
<div class="grid">
{skills_html}
</div>
</section>

<div class="cols">
<section aria-labelledby="recognition">
<h2 id="recognition">Recognition</h2>
<ul class="plain">
""" + "\n".join(f"<li>{E(r)}</li>" for r in D["recognition"]) + f"""
</ul>
</section>
<section aria-labelledby="affiliations">
<h2 id="affiliations">Affiliations &amp; community</h2>
<ul class="plain">
""" + "\n".join(f"<li><strong>{E(a['name'])}</strong> — {E(a['detail'])}</li>" for a in D["affiliations"]) + f"""
</ul>
</section>
</div>

<section class="block" aria-labelledby="education">
<div class="section-head"><h2 id="education">Education</h2></div>
<ul class="plain">
""" + "\n".join(f"<li><strong>{E(e['name'])}</strong> — {E(e['detail'])}</li>" for e in D["education"]) + f"""
</ul>
<p><strong>Languages.</strong> {E(D['languages'])}</p>
</section>

<section class="block" aria-labelledby="elsewhere">
<div class="section-head"><h2 id="elsewhere">Elsewhere</h2></div>
<ul class="plain">
{links_html}
</ul>
<p class="muted measure">Machine-readable: <a href="../profile.json"><code>profile.json</code></a> ·
<a href="../llms.txt"><code>llms.txt</code></a> ·
<a href="../agent-card.json"><code>agent-card.json</code></a>.
Disclosure — public: {E(D['disclosure']['public'])}
Qualified: {E(D['disclosure']['qualified'])} Private: {E(D['disclosure']['private'])}</p>
</section>
""" + site_footer("../")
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
for p in PF["projects"]:
    built = "\n".join(f"<li>{E(b)}</li>" for b in p["built"])
    links = "".join(f'<a href="{E(l["url"])}" rel="noopener">{E(l["label"])} ↗</a>' for l in p["links"])
    if p["id"] == "immersia":
        links = '<a href="immersia/"><strong>Full case study →</strong></a>' + links
    projects_html += f"""
<article class="project" id="{p['id']}">
<figure>{motif_svg(p['motif'])}<figcaption>System diagram, not a photograph — {E(p['kind'])}.</figcaption></figure>
<div>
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

work_html = work_head(f"{D['name']} — {PF['title']}: {PF['headline']}", PF["intro"], WORK_URL, portfolio_ld) + f"""
<section class="page-hero page-hero--interior">
<p class="eyebrow">{E(PF['title'])}</p>
<h1>{E(PF['headline'])}</h1>
<p class="lede">{E(PF['intro'])}</p>
<p class="note">{E(PF['note'])}</p>
</section>

<section class="block" aria-labelledby="projects">
<div class="section-head"><h2 id="projects">Selected projects</h2></div>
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
immersia_html = work_head(f"Immersia — case study · {D['name']}", im["summary"],
                           WORK_URL + "immersia/", im_ld, "../../") + f"""
<section class="page-hero page-hero--interior">
<p class="eyebrow">Work · Case study · {E(im['period'])} · {E(im['place'])}</p>
<h1>Immersia</h1>
<p class="lede">{E(im['summary'])}</p>
<p class="role">{E(im['role'])} · {E(im['kind'])}</p>
</section>
<figure class="hero-figure">{motif_svg('rings')}<figcaption>One shared moment, four surfaces. The guide conducts; the place remains the main screen.</figcaption></figure>
<div class="cols">
<section><h2>The problem</h2><p>{E(im['problem'])}</p></section>
<section><h2>The decision</h2><p>{E(im['decision'])}</p></section>
</div>
<section class="block"><h2>Four surfaces, one attention</h2>
<div class="grid">{surfaces_html}</div></section>
<section class="block"><h2>Design principles</h2>
<div class="grid">{principles_html}</div></section>
<section class="block"><h2>What is built</h2>
<ul class="facts">{built_html}</ul>
<p class="status">{E(im['status'])}</p>
<p class="links">{links_html}<a href="../">← All selected work</a></p>
</section>
""" + site_footer("../../")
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
