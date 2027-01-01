#!/usr/bin/env python3
"""Generate every public artifact from data.json (site layer: design,
stations, editorial copy) + canon/site.json (factual snapshot of the
private canon, resolved by canon_ref; see refresh_canon.py).
Outputs: index.html, profile.json, llms.txt, agent-card.json,
.well-known/agent-card.json (identical A2A discovery copy),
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

# ---------- Canon wiring (v14) ----------
# Facts live in the private canon (eloigerard/perso, career/build/site.json)
# and reach this public repo only as the committed, filtered snapshot
# canon/site.json (see refresh_canon.py). data.json keeps the site layer:
# design tokens, menu/stations, editorial copy, illustrations, SEO and
# display wording. Every canon_ref in data.json is resolved here against
# the snapshot; a missing id fails the build loudly, never silently.
SNAP = json.loads((HERE / "canon" / "site.json").read_text())
CANON = {}
for _section in ("works", "events", "people", "media", "press", "testimonials",
                 "positions", "skills", "education", "awards"):
    for _entity in SNAP[_section]:
        CANON[_entity["id"]] = _entity
for _key, _logo in SNAP["logos"].items():
    CANON["logo:" + _key] = _logo

def _collect_refs(o, acc):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("canon_ref", "logo_ref", "media_ref") and isinstance(v, str):
                acc.add(v)
            elif k in ("canon_refs", "logo_refs", "media_refs") and isinstance(v, list):
                acc.update(x for x in v if isinstance(x, str))
            else:
                _collect_refs(v, acc)
    elif isinstance(o, list):
        for x in o:
            _collect_refs(x, acc)
    return acc

_missing = sorted(r for r in _collect_refs(D, set()) if r not in CANON)
if _missing:
    raise SystemExit("generate: canon_ref absent from canon/site.json: "
                     + ", ".join(_missing)
                     + " (refresh the snapshot: python3 refresh_canon.py)")
_forbidden = [s for s in ("Puppedy", "ECRU", "AIIB", "46,xx", "US Ghost")
              if s in json.dumps(SNAP, ensure_ascii=False)]
if _forbidden:
    raise SystemExit("generate: forbidden content in canon snapshot: "
                     + ", ".join(_forbidden))

def _period(entity):
    start = str(entity.get("start") or entity.get("startDate") or "")[:4]
    end = entity.get("end") or entity.get("endDate")
    end = str(end)[:4] if end else None
    if not end:
        return f"{start}\u2013present"
    return start if start == end else f"{start}\u2013{end}"

# Portfolio: period and exact role come from the canon work, not data.json.
for _project in D["portfolio"]["projects"]:
    _work = CANON[_project["canon_ref"]]
    _project["period"] = _period(_work)
    _project["role"] = _work["role"]
# Testimonials: the quote is the canon quote, verbatim.
for _t in D["testimonials"]:
    _quote = CANON[_t["canon_ref"]]["quote"]
    if _t.get("quote_sentences"):  # verbatim excerpt, card never scrolls
        _quote = ". ".join(_quote.split(". ")[:_t["quote_sentences"]]) + "."
    _t["quote"] = _quote
# Display lists resolved from their canon references.
D["recognition"] = [r["display"] for r in D["recognition"]]
D["talks"] = [t["display"] for t in D["talks"]]
D["jury_mentoring"] = [j["display"] for j in D["jury_mentoring"]]
D["clients"] = [c["display"] for c in D["clients"]]
# Press entries the canon export already carries must not drift from it.
for _p in D["press"]:
    if not _p.get("canon_pending_export"):
        _canon_press = CANON.get(_p["canon_id"])
        if _canon_press is None or _canon_press["url"] != _p["url"]:
            raise SystemExit("generate: press entry drifted from canon: "
                             + _p["canon_id"])

IMG = D["url"] + "eloi.jpg"

# v16 (Eloi 2027-01-01): public alt text is short English, traced to the
# canon media id. Internal canon labels (French, aggregate names) never
# reach the page; the canon itself is unchanged (see report: canon facts
# to validate).
ALT_OVERRIDES = {
 "media:immersia-platform-cover-immersia-hero": "A guide and guests with phones at a historic building, New York",
 "media:city-layer-tours-cover-clt-smart-glasses-grand-central": "A guest wearing smart glasses in Grand Central Terminal",
 "media:immersia-platform-cover-immersia-nyc-glasses-film": "A crowd in Grand Central Terminal, film still",
 "media:drift-king-legend-cover-drift-king-legend-maxres": "The Drift King brand film cover",
 "media:drift-king-legend-photo-drift-king-prod-03": "The Drift King production in Karuizawa",
 "media:city-layer-tours-cover-clt-reel-grand-central-cover": "Grand Central Terminal main concourse",
 "media:misc-cover-eloi-rob-portrait-1": "Eloi Gerard and Rob Ellis in Shanghai",
 "media:city-layer-tours-photo-030-hollywood-film-tour-group": "A guided film tour group in Hollywood",
 "media:city-layer-tours-photo-dtla-walking-tour-guide-storytelling-moment-with-guests-in-shaded-plaza": "A guide telling a story to guests in a shaded plaza",
 "media:anna-cover-anna-virtual-concierge-video": "Anna, the virtual concierge, on a hotel guest phone",
 "media:thomas-cook-bhutan-cover-bhutan-kingdom-happiness": "Bhutan: A Kingdom of Happiness, 360 film cover",
 "media:city-layer-tours-photo-dtla-walking-tour-tour-group-at-grand-central-market-exterior-arcade": "A tour group at Grand Central Market, Los Angeles",
 "media:immersia-platform-screenshot-play-screenshot-1": "Immersia app screenshot",
 "media:immersia-platform-screenshot-app-join": "Joining an Immersia tour by QR code",
 "media:immersia-platform-screenshot-features-ai-translation-hero": "Immersia live captions and AI translation",
 "media:immersia-platform-cover-immersia-nyc-grand-central-photo": "Grand Central Terminal, New York",
 "media:immersia-platform-cover-immersia-teaser-final-cover": "Immersia teaser cover",
 "media:metro-20th-anniversary-photo-072": "Metro 20th anniversary 360 film, Shanghai",
 "media:miele-cover-miele-house-shanghai": "Miele House Shanghai, 360 video cover",
 "media:cannibal-cover-cannibal-trailer": "Cannibal feature film cover",
 "media:andys-world-cover-end-andys-world-keyart": "Andy's World key art",
 "media:pipe-dream-co-cover-end-pipe-dream-keyart": "Pipe Dream Co key art",
 "media:talks-speaking-photo-photo-01-4": "XR-Story community event",
 "media:talks-speaking-photo-photo-02-4": "XR-Story community event in Shanghai",
 "media:talks-speaking-photo-photo-01-3": "Speaking at an XR event",
 "media:talks-speaking-photo-photo-01-5": "Speaking at a conference panel",
 "media:city-layer-tours-photo-dtla-walking-tour-tour-group-circle-discussion-in-urban-plaza": "A tour group in a circle discussion, Los Angeles",
 "media:city-layer-tours-photo-xreal-air-glasses": "Smart glasses on a guided tour",
 "media:immersia-platform-screenshot-demo-new-york-hero": "Immersia New York demo",
 "media:eloi-vr-eloi-vr-1013": "Eloi Gerard wearing a VR headset",
 "media:city-layer-tours-photo-angels-flight-downtown-los-angeles-walking-tour": "Angels Flight, downtown Los Angeles walking tour",
 "media:hyatt-romance-photo-wechatimg2951": "Romance, Hyatt Weddings VR event",
 "media:plot-point-filmography-cover-cannes-interview-eloi": "Eloi Gerard interviewed at Cannes",
 "media:fuzhou-cover-fuzhou-360vr": "Fuzhou: A Travel Through Time, 360 cover",
}
def alt_for(ref, entity):
    return ALT_OVERRIDES.get(ref, entity.get("alt", ""))

def first_sentence(text):
    """First sentence, exactly one final period (v16: no double points)."""
    head = text.split(". ")[0].rstrip(".")
    return head + "."

# ---------- Analytics (dedicated GA4, v14) ----------
# This personal site has its own GA4 property (data.json "analytics").
# It must never reuse a product property: the previous shared GTM
# container sent this site's traffic to the City Layer Tours property
# and loaded a Meta Pixel. gtag.js loads async; one page_view per page
# load, station navigation emits a sober station_view event, no
# personal data is sent.
GA4 = D.get("analytics", {}).get("ga4_id", "")
_ga_head = """<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
gtag('js',new Date());gtag('config','%s');</script>""" % (GA4, GA4)
_ga_body = ""

DESC = (f"{D['name']} — {D['title']}. {D['headline']} "
        "Brussels, Shanghai, Los Angeles, New York.")

# ---------- Design system (one token set for every page) ----------
# Tokens live in data.json ("design"); this block renders them as CSS custom
# properties + design-tokens.json, then one shared stylesheet. Components use
# var(--...) only: no colour, font or size literals outside the token block.
DSN = D["design"]

def _vars(prefix, group):
    return "".join(f"--{prefix}-{k}:{v};" for k, v in group.items())

_token_css = ":root{color-scheme:dark;" + _vars("color", DSN["color"]["dark"])
for _group in ("font", "text", "leading", "tracking", "weight", "space", "radius", "shadow", "layout", "border"):
    _token_css += _vars(_group, DSN[_group])
_token_css += "}"
# D9: dark everywhere, no light scheme.

COMPONENT_CSS = """
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--color-bg);color:var(--color-text);
font:var(--text-base)/var(--leading-body) var(--font-sans);font-weight:var(--weight-light);
font-optical-sizing:auto;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
main{max-width:var(--layout-wide);margin:0 auto;padding:var(--space-2xl) var(--layout-gutter) var(--space-4xl)}
.brand,h1,h2,h3,.lede,.index .t,.project h2,.cols h2{font-family:var(--font-sans);
font-optical-sizing:auto;line-height:var(--leading-heading)}
h1,h2,h3,.brand,.index .t,.project h2,.cols h2{font-weight:var(--weight-light)}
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
background:transparent;color:var(--color-accent);border:.5px solid var(--color-accent);border-radius:var(--radius-pill);
padding:.62rem 1.35rem;cursor:pointer;
transition:transform .15s ease,box-shadow .22s ease,background .2s ease}
button:hover{transform:translateY(-1px);box-shadow:var(--shadow-md)}
button:active{transform:translateY(0) scale(.97);box-shadow:none}
code{font-size:.92em}
.index{list-style:none;padding:0;margin:0}
.index li{border:0}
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
.facts li{padding:var(--space-sm) 0;border:0}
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
.site-footer{margin-top:var(--space-xl);padding-top:var(--space-sm);border-top:var(--border-width) solid var(--color-line);
font-family:var(--font-sans);font-size:.72rem;color:var(--color-muted);line-height:1.45}
.site-footer p{margin:.15rem 0}.site-footer nav{display:flex;gap:.4rem .7rem;flex-wrap:wrap;font-size:.72rem}
.video-embed{aspect-ratio:16/9;width:100%;border:0;border-radius:var(--radius-card);background:var(--color-panel)}
.journey{list-style:none;padding:0;margin:0}.journey li{padding:var(--space-md) 0;border:0}
.journey h3{margin:.1rem 0}.journey .meta{color:var(--color-muted);font-family:var(--font-sans);font-size:var(--text-caption);letter-spacing:var(--tracking-wide);text-transform:uppercase}
.hero-grid img{filter:grayscale(1) contrast(1.06);transition:filter .35s ease}
.hero-grid img:hover,.hero-grid img:active,.hero-grid img:focus-visible{filter:grayscale(0)}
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
# v6 (Eloi 2026-12-31): background = AI night-street video scrubbed by scroll,
# one street per menu city later (Brussels/Shanghai/LA/NY); prototype = NY on
# every non-CV page. Splat code/config kept behind its flag, not loaded.
BG = D.get("background", {})
# v11 (Eloi 2026-12-31): ONE street for the whole site, independent of the
# menu. The AI night-street frame series (sprite) is the only background:
# every forward navigation advances one step through it, backward walks it
# back, end of series loops. Place photos survive as media-card thumbs only.
BG_STREET = BG.get("street", {}) if BG.get("mode") == "sprite" else {}
BG_SPRITE = bool(BG.get("enabled") and BG_STREET.get("sprite"))
BG_THUMBS = BG.get("media_thumbs", {})
def bg_presence(page):
    return BG_STREET.get("page_presence", {}).get(page, BG_STREET.get("presence", 0.94))
WORLD = bool(BG_SPRITE or SPLAT.get("enabled"))
_g = SPLAT.get("grade", {})
_grade = ("filter:grayscale(%s) sepia(%s) saturate(%s) contrast(%s) brightness(%s);"
          % (_g.get("grayscale", 0), _g.get("sepia", 0), _g.get("saturate", 1),
             _g.get("contrast", 1), _g.get("brightness", 1))) if WORLD else ""
WORLD_CSS = ("""
/* World: every page lives inside the splat; DOM panels are the site */
html:has(body.world){scroll-snap-type:y mandatory}
body.world{background:var(--color-bg)}
.world-bg{position:fixed;inset:0;z-index:0;overflow:hidden;pointer-events:none;
background:linear-gradient(180deg,var(--color-bg-soft),var(--color-bg))}
.world-bg canvas{width:100%;height:100%;display:block;opacity:0;transition:opacity 1.6s ease;__GRADE__}
body.world-on .world-bg canvas{opacity:1}
.world-media{position:absolute;inset:-3%;will-change:transform}
.world-media img,.world-media video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:62% 50%;display:block}
.world-media img{opacity:0;transition:opacity 1.4s ease;filter:grayscale(1) contrast(1.08) brightness(1.12)}
.world-media canvas{filter:brightness(1.38) contrast(1.05)}
body.world-on .world-media img{opacity:.94}
.world-media video,.world-media canvas{opacity:0;transition:opacity 1.2s ease}
body.world-on .world-media video,body.world-on .world-media canvas{opacity:1}
.world-media canvas{position:absolute;inset:0;width:100%;height:100%}
.world-veil{position:fixed;inset:0;z-index:1;pointer-events:none;
background:linear-gradient(180deg,color-mix(in oklab,var(--color-bg),transparent 14%),color-mix(in oklab,var(--color-bg),transparent 44%) 32%,color-mix(in oklab,var(--color-bg),transparent 44%) 68%,color-mix(in oklab,var(--color-bg),transparent 10%))}
body.world main{position:relative;z-index:2;max-width:none;padding:0}
.station{height:100svh;scroll-snap-align:start;scroll-snap-stop:always;
display:grid;place-items:center;
padding:var(--space-xl) var(--space-2xl) var(--space-xl) calc(var(--layout-gutter) + 11rem)}
/* v4: cards never scroll — one idea per station, sized to fit, void around */
.panel{width:min(var(--layout-wide),100%);max-width:42rem;overflow:visible;
background:color-mix(in oklab,var(--color-surface),transparent 30%);
backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);
border:var(--border-width) solid var(--color-line);border-radius:var(--radius-panel);
box-shadow:var(--shadow-md);padding:var(--space-lg) var(--space-2xl);
will-change:transform,opacity}
.panel--wide{max-width:46rem}
.panel .station-title{font-size:var(--text-h2-lg);line-height:1.12;letter-spacing:var(--tracking-tight);margin:0 0 var(--space-md)}
.panel .project h2{font-size:var(--text-h2-lg)}
.panel .project--flagship h2{font-size:var(--text-h1-page)}
.panel .project .lede{font-size:1.05rem}
.panel figure svg{max-height:8rem;width:auto;max-width:100%;margin:0 auto}
.panel .video-embed{width:min(100%,15.5rem);margin:0 auto;display:block}
.panel .journey{display:grid;grid-template-columns:1fr 1fr;gap:0 var(--space-xl)}
.panel .journey li{padding:var(--space-sm) 0}
.panel .timeline li{margin:var(--space-md) 0}
.panel .detail{color:var(--color-muted);font-size:var(--text-small)}
.panel .facts li{padding-top:var(--space-sm);padding-bottom:var(--space-sm)}
.plain-index{list-style:none;padding:0;margin:var(--space-lg) 0 0}
.plain-index li{display:grid;grid-template-columns:3rem 1fr auto;gap:1rem;align-items:baseline;
padding:var(--space-md) var(--space-sm);border:0}
.plain-index .n{color:var(--color-muted);font-size:.9rem}
.plain-index .t{font-size:var(--text-index);font-weight:var(--weight-light)}
.plain-index .s{color:var(--color-muted);font-size:var(--text-small);text-align:right}
.panel .project{grid-template-columns:1fr;gap:var(--space-lg)}
.panel figure{padding:var(--space-md);width:fit-content;max-width:100%;margin:0 auto}
.panel .grid{gap:var(--space-md)}
.panel .card{background:transparent;box-shadow:none}
.panel .card:hover{transform:none;box-shadow:none}
.skill-list{list-style:none;padding:0;margin:0}
.skill-list li{padding:var(--space-sm) 0;border:0}
.skill-list h3{margin:0 0 var(--space-xs)}
.skill-list p{margin:0;color:var(--color-muted);font-size:var(--text-small)}
.panel .page-hero{padding:0}
.panel .page-hero::before{display:none}
.panel section.block,.panel .contact-band{margin-top:0}
.panel .section-head{border-top:0;padding-top:0}
.panel .project{padding:0;border-bottom:0}
.panel footer{margin-top:var(--space-xl)}
.station-nav{position:fixed;z-index:10;left:var(--layout-gutter);top:50%;transform:translateY(-50%);
display:flex;flex-direction:column;gap:var(--space-sm);align-items:flex-start;
max-height:96svh;overflow-y:auto;scrollbar-width:none;
font-family:var(--font-sans);font-size:var(--text-caption)}
.station-nav .nav-brand{background:none;border:0;backdrop-filter:none;-webkit-backdrop-filter:none;font-family:var(--font-sans);font-weight:var(--weight-bold);
font-size:1.05rem;color:var(--color-text);text-decoration:none;margin-bottom:var(--space-sm);
text-shadow:0 1px 12px var(--color-bg)}
.station-nav .nav-group{display:flex;flex-direction:column;gap:var(--space-xs);align-items:flex-start}
.station-nav .nav-sub{display:flex;flex-direction:column;gap:var(--space-xs);align-items:flex-start;
margin-left:var(--space-lg);padding-left:var(--space-sm);
border-left:var(--border-width) solid var(--color-line)}
.station-nav .nav-sub button{font-size:.92em;padding:.22rem .65rem;font-weight:var(--weight-semibold)}
.station-nav{gap:var(--space-xs)}
.station-nav .nav-group2{display:flex;flex-direction:column;gap:var(--space-xs);align-items:flex-start}
.station-nav .nav-subsub{display:none;flex-direction:column;gap:var(--space-xs);align-items:flex-start;
margin-left:var(--space-lg);padding-left:var(--space-sm);border-left:var(--border-width) solid var(--color-line)}
.station-nav .nav-group2.open .nav-subsub{display:flex}
.station-nav .nav-subsub button,.station-nav .nav-subsub a{font-size:.88em;padding:.18rem .6rem;font-weight:var(--weight-regular)}
.station-nav button.nav-subhead[aria-current="true"]{color:var(--color-accent);background:color-mix(in oklab,var(--color-surface),transparent 18%);border-color:var(--color-accent)}
.print-only{display:none}
.station-nav a,.station-nav button{background:color-mix(in oklab,var(--color-surface),transparent 18%);
color:var(--color-muted);border:var(--border-width) solid var(--color-line);
border-radius:var(--radius-pill);padding:.32rem .8rem;font-weight:var(--weight-semibold);
text-decoration:none;backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);box-shadow:none}
.station-nav a[aria-current="page"],.station-nav button[aria-current="true"]{
color:var(--color-accent)}
.world-hint{position:fixed;z-index:10;left:50%;bottom:var(--space-lg);transform:translateX(-50%);
font-family:var(--font-sans);font-size:var(--text-caption);color:var(--color-muted);
background:color-mix(in oklab,var(--color-surface),transparent 22%);
border:var(--border-width) solid var(--color-line);border-radius:var(--radius-pill);
padding:.35rem 1rem;pointer-events:none;white-space:nowrap;
backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);transition:opacity .6s ease}
body.world-deep .world-hint{opacity:0}
body.world-dragging,body.world-dragging *{user-select:none;-webkit-user-select:none;cursor:grabbing}

/* v8: latest D9 design integrated from main; gold revised darker, finer rule */
.panel{border-width:.5px}
.station-nav a,.station-nav button{border-width:.5px}
@media print{:root{--color-accent:__PRINT_GOLD__}}
/* v8 hierarchy: + amplified hierarchy (Eloi:
   the important more important, the less important less; void doubled) */
.panel{max-width:44rem;background:color-mix(in oklab,var(--color-surface),transparent 42%);
padding:var(--space-xl) var(--space-2xl)}
.panel--wide{max-width:48rem}
.panel .eyebrow{font-size:var(--text-eyebrow);letter-spacing:var(--tracking-wide);
margin:0 0 var(--space-lg)}
.panel .station-title{font-size:var(--text-h2-lg);line-height:1.12;
margin:0 0 var(--space-lg)}
.panel h1{margin:0 0 var(--space-xl)}
.panel .lede{font-size:var(--text-lede);line-height:1.5;margin:0 0 var(--space-lg)}
.panel p{margin:0 0 var(--space-md)}
.panel .detail,.panel .note,.panel .muted,.panel .meta,.panel .place,.panel .when,
.panel .timeline p,.panel .card p,.panel .skill-list p,.panel .journey .detail{
font-size:var(--text-small);line-height:1.55;color:var(--color-muted)}
.panel .facts li,.panel .skill-list li,.panel .journey li{padding-top:var(--space-sm);padding-bottom:var(--space-sm)}
.panel .timeline li{margin:var(--space-lg) 0}
.plain-index li{padding:var(--space-lg) var(--space-sm)}
.plain-index .n{font-size:.74rem}
.plain-index .t{font-size:var(--text-index)}
.plain-index .s{font-size:.76rem;letter-spacing:var(--tracking-meta)}
.panel footer,.panel .site-footer{font-size:.72rem;color:var(--color-muted);margin-top:var(--space-2xl)}
.panel h3{font-size:1rem;margin:0 0 var(--space-sm)}
.hero-grid{gap:var(--space-3xl)}
@media(orientation:portrait){
.station{padding:var(--space-md) var(--space-md) var(--space-md) calc(var(--space-md) + 6.2rem)}
.panel{max-width:100%;padding:var(--space-md) var(--space-lg)}
.panel .journey{grid-template-columns:1fr}
.panel .journey .meta{display:inline;margin-right:.6rem}
.panel .journey h3{display:inline}
.panel .journey .detail{margin:.2rem 0 0}
.panel .station-title{font-size:1.625rem;line-height:1.12;margin:0 0 var(--space-lg)}
.panel .eyebrow{margin:0 0 var(--space-lg)}
.panel .lede{font-size:1.0625rem;margin:0 0 var(--space-md)}
.panel .facts li{padding-top:.32rem;padding-bottom:.32rem}
.panel footer{margin-top:var(--space-lg)}
.plain-index li{grid-template-columns:2.2rem 1fr}.plain-index .s{display:none}
.station-nav{left:var(--space-sm);font-size:.68rem;max-width:6.4rem;gap:var(--space-xs)}
.station-nav .nav-sub{margin-left:var(--space-sm)}
.station-nav .nav-subsub{margin-left:var(--space-sm)}
.station-nav a,.station-nav button{text-align:left;line-height:1.25}
.station-nav .nav-brand{font-size:.85rem;max-width:4.6rem;line-height:1.15}
.station-nav a,.station-nav button{padding:.24rem .5rem}
.world-hint{display:none}
.panel .hero-grid img{width:calc(var(--layout-avatar)*.62);height:calc(var(--layout-avatar)*.62)}}
body.world-solid{background:var(--color-bg)}
body.world-solid .world-bg,body.world-solid .world-veil{display:none}
body.world-solid .panel{background:var(--color-bg-soft)}
@media(prefers-reduced-motion:reduce){.world-bg canvas,.world-media video,.world-media img{transition:none}
html:has(body.world){scroll-snap-type:none}}

/* v9 (Eloi 2026-12-31): no hint; menu in exact D9 language (text + fine
   rule, NO filled gold pill — the fill read as bright yellow); wider fluid
   proportions; canon media formatted by one automatic system. */
.world-hint{display:none!important}
.station-nav a,.station-nav button{background:transparent;border:0;border-radius:0;
box-shadow:none;backdrop-filter:none;-webkit-backdrop-filter:none;
color:var(--color-muted);font-weight:var(--weight-regular);
padding:.16rem 0 .16rem .75rem;position:relative;text-align:left;line-height:1.3}
.station-nav a::before,.station-nav button::before{content:"";position:absolute;
left:0;top:50%;width:1px;height:0;background:var(--color-accent);
transform:translateY(-50%);transition:height .25s ease}
.station-nav a:hover,.station-nav button:hover{color:var(--color-text)}
.station-nav a[aria-current="page"],.station-nav button[aria-current="true"],
.station-nav button.nav-subhead[aria-current="true"]{background:transparent;
color:var(--color-accent);border-color:transparent;font-weight:var(--weight-medium)}
.station-nav a[aria-current="page"]::before,
.station-nav button[aria-current="true"]::before{height:1.05em}
.station-nav .nav-brand{padding-left:0;color:var(--color-text);font-weight:var(--weight-medium)}
.station-nav .nav-brand::before{display:none}
.station-nav .nav-sub,.station-nav .nav-subsub{border-left:.5px solid var(--color-line);
margin-left:.35rem;padding-left:.55rem}
button#reveal{background:transparent;color:var(--color-accent);
border:.5px solid var(--color-accent);border-radius:var(--radius-pill)}
button#reveal:hover{background:color-mix(in oklab,var(--color-accent),transparent 88%)}
/* Fluid proportions: wider central column, place still present at edges */
.station{padding:clamp(1.25rem,4vh,3rem) clamp(1.5rem,6vw,7rem)
clamp(1.25rem,4vh,3rem) calc(var(--layout-gutter) + clamp(10.5rem,15vw,13.5rem))}
.panel{width:100%;max-width:clamp(44rem,64vw,58rem);
padding:clamp(1.75rem,4.5vh,3.25rem) clamp(2rem,4vw,4rem)}
.panel--wide{max-width:clamp(48rem,70vw,64rem)}
.panel .lede{max-width:62ch}
.panel p{max-width:68ch}
.panel .video-embed{width:min(100%,26rem)}
.hero-grid img{width:clamp(7rem,12vw,10rem);height:clamp(7rem,12vw,10rem)}
@media(min-width:1800px){.panel{max-width:62rem}.panel--wide{max-width:68rem}}
@media(max-width:1100px){.station{padding-left:calc(var(--layout-gutter) + 10rem)}
.panel{max-width:min(52rem,100%)}}
/* v12 (Eloi 2026-12-31): canon illustrations per station, one D9 format.
   Banner figure inside the card, deep B&W grade, discreet caption+credit,
   lazy. Config: data.json illustrations.stations (page:station). */
.panel .illustration{margin:0 0 var(--space-lg);padding:0;border:0;background:transparent;width:100%}
.illustration .ill-frame{aspect-ratio:21/8;overflow:hidden;background:var(--color-bg-soft)}
.illustration img{width:100%;height:100%;object-fit:cover;display:block;
filter:grayscale(1) contrast(1.08) brightness(.85);transition:filter .35s ease}
.illustration:hover img{filter:grayscale(.25) contrast(1.05) brightness(.95)}
.illustration figcaption{font-size:.72rem;color:var(--color-muted);margin-top:.45rem}
.illustration--strip .ill-frame{aspect-ratio:21/3}
.illustration--strip figcaption{display:none}
.panel .illustration--strip{margin-bottom:var(--space-md)}
@media(orientation:portrait){.illustration{margin-bottom:var(--space-md)}
.illustration .ill-frame{aspect-ratio:21/7}.illustration figcaption{display:none}}
@media print{.illustration{display:none}}
/* v15 (Eloi 2026-12-31): canon media galleries + logo rows. Real canon
   images (candidate, rights own) replace generic place strips; logos
   render monochrome-light on black, harmonised height, no white boxes. */
.illustration--gallery .ill-grid{display:grid;gap:.45rem;height:clamp(6.5rem,15vh,9.5rem)}
.illustration--gallery .ill-frame{position:relative;height:100%;aspect-ratio:auto}
.illustration--gallery img{position:absolute;inset:0}
.illustration--gallery[data-count="2"] .ill-grid{grid-template-columns:1.6fr 1fr}
.illustration--gallery[data-count="3"] .ill-grid{grid-template-columns:1.5fr 1fr 1fr}
.illustration--gallery[data-count="4"] .ill-grid{grid-template-columns:1.4fr 1fr 1fr 1fr}

.illustration--gallery figcaption{display:block}
.logo-row{display:flex;flex-wrap:wrap;align-items:center;gap:1.1rem 1.9rem;
margin:var(--space-lg) 0 0;padding:0}
.logo-row img{height:1.55rem;width:auto;max-width:8.5rem;object-fit:contain;
display:block;opacity:.86}
.logo-row img.logo--silhouette{filter:grayscale(1) brightness(0) invert(1)}
.logo-row img.logo--invert{filter:grayscale(1) invert(1);mix-blend-mode:screen}
.logo-row img.logo--natural{filter:grayscale(.35) brightness(1.05)}
.logo-row--small img{height:1.15rem;max-width:6.5rem}
@media(max-height:850px){.illustration--gallery .ill-grid{height:6.2rem}.logo-row{margin-top:var(--space-md)}.logo-row img{height:1.1rem}}
@media(orientation:portrait){.illustration--gallery .ill-grid{height:clamp(5rem,12vh,7.5rem)}
.logo-row{gap:.7rem 1.1rem;margin-top:var(--space-md)}
.logo-row img{height:1.05rem;max-width:5.5rem}}
@media print{.logo-row img{filter:grayscale(1);mix-blend-mode:normal;opacity:1}}
/* Canon media: one automatic format — D9 grade, constant ratio, discreet
   caption, lazy. Config lives in data.json; curation cleanup comes later. */
.media-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(11rem,1fr));
gap:var(--space-md);margin:var(--space-lg) 0 0}
.media-card{display:block;text-decoration:none;color:var(--color-text);
border:.5px solid var(--color-line);border-radius:var(--radius-panel);
overflow:hidden;background:color-mix(in oklab,var(--color-surface),transparent 35%)}
.media-card .media-thumb{aspect-ratio:16/9;overflow:hidden;background:var(--color-bg-soft)}
.media-card img{width:100%;height:100%;object-fit:cover;display:block;
filter:grayscale(1) contrast(1.08) brightness(.82);transition:filter .35s ease,transform .5s ease}
.media-card:hover img{filter:grayscale(.25) contrast(1.05) brightness(.95);transform:scale(1.03)}
.media-card .media-body{padding:var(--space-sm) var(--space-md) var(--space-md)}
.media-card .media-kind{font-size:var(--text-eyebrow);letter-spacing:var(--tracking-wide);
text-transform:uppercase;color:var(--color-accent);margin:0 0 .3rem}
.media-card .media-title{font-size:.98rem;line-height:1.35;margin:0;font-weight:var(--weight-regular)}
.media-card .media-meta{font-size:.74rem;color:var(--color-muted);margin:.3rem 0 0}
.media-card figure{padding:var(--space-md);border:0;background:transparent}
.archive-index{list-style:none;padding:0;margin:var(--space-lg) 0 0;display:grid;
grid-template-columns:1fr 1fr;gap:var(--space-sm) var(--space-xl)}
.archive-index li{font-size:.92rem;line-height:1.4}
.archive-index a{color:var(--color-text);text-decoration:none}
.archive-index a:hover{color:var(--color-accent)}
.archive-index .s{display:block;color:var(--color-muted);font-size:.76rem}
.media-strip{display:grid;grid-template-columns:repeat(auto-fit,minmax(8rem,1fr));
gap:var(--space-sm);margin:var(--space-lg) 0 0}
@media(orientation:portrait){
.station{padding:var(--space-md) var(--space-md) var(--space-md) calc(var(--space-md) + 6.4rem)}
.panel{max-width:100%;padding:var(--space-md) var(--space-lg)}
.station-nav a,.station-nav button{padding:.14rem 0 .14rem .55rem}
.media-grid,.media-strip{grid-template-columns:1fr 1fr;gap:var(--space-sm)}
.archive-index{gap:.45rem .8rem;margin-top:var(--space-md)}
.archive-index li{font-size:.78rem;line-height:1.3}
.archive-index .s{display:none}
.media-card .media-thumb{aspect-ratio:2.7/1}
.media-card .media-body{padding:.4rem .6rem .55rem}
.media-card .media-title{font-size:.78rem;line-height:1.28}
.media-card .media-meta{display:none}
.panel .station-title{font-size:1.9rem}
.panel .lede{font-size:1rem}
.panel h1{font-size:2.6rem;margin:0 0 var(--space-md)}
.panel .hero-grid img{width:6.2rem;height:6.2rem}
.panel .site-footer{font-size:.62rem;line-height:1.35;margin-top:var(--space-md)}
.panel .site-footer nav{gap:.25rem .5rem;font-size:.62rem}}

/* v10 (Eloi 2026-12-31): advance through the place, Street-View style.
   JS stage: stations are fixed points in the place, no vertical descent;
   the card emerges from depth at the anchor reached. No-JS keeps the
   stacked, scrollable stations (SEO / zero information loss). */
body.world-on .world-media img{opacity:var(--bg-presence,.94)}
body.world-on .world-media canvas{opacity:var(--bg-presence,.94)}
body.world-stage{overflow:hidden;height:100svh}
body.world-stage main{position:fixed;inset:0;z-index:2}
body.world-stage .station{position:absolute;inset:0;height:100svh;
visibility:hidden;pointer-events:none;perspective:1200px}
body.world-stage .station.is-current,body.world-stage .station.is-entering,
body.world-stage .station.is-leaving{visibility:visible}
body.world-stage .station.is-current{pointer-events:auto;z-index:2}
body.world-stage .station.is-entering{z-index:3}
body.world-stage .station.is-leaving{z-index:1}
body.world-stage .panel{transform-origin:50% 46%;backface-visibility:hidden}
/* v10 lists (Eloi): no bullet dashes, no separator rules between items —
   void and hierarchy only, items separated by space. */
.panel .facts li{padding:.55rem 0}
.panel .skill-list li,.panel .journey li{padding:var(--space-md) 0}
.panel .plain-index li{padding:var(--space-md) var(--space-sm)}
.panel .site-footer{border-top:0}
@media(orientation:portrait){.panel .facts li{padding:.34rem 0}
.panel .skill-list li,.panel .journey li{padding:.45rem 0}}
@media print{body.world-stage{overflow:visible;height:auto}
body.world-stage main{position:static}
body.world-stage .station{position:static;visibility:visible;pointer-events:auto}}
@media print{html:has(body.world){scroll-snap-type:none}
.world-bg,.world-veil,.station-nav,.world-hint,.site-footer{display:none!important}
body.world main{position:static}
.station{height:auto;display:block;padding:0}
.panel{opacity:1!important;transform:none!important;max-height:none;overflow:visible;background:transparent;border:0;box-shadow:none;
backdrop-filter:none;-webkit-backdrop-filter:none;padding:0 0 var(--space-xl);max-width:none}
.print-only{display:block}}
/* v16 (Eloi 2027-01-01, passes 1+2): zero overflow at 1920x1080,
   1280x800 and 430x932 on every station; 1-2 strong images; density
   scale; captioned logos; press lists; contact reveal first and large;
   print CV on real white. Measured station by station in Chrome. */
.panel{overflow-wrap:break-word}
.panel p,.panel li{hyphens:auto}
.illustration--gallery[data-count="1"] img{object-position:50% 26%}
.panel img{max-width:100%}
.eyebrow .eyebrow-line{display:block}
.illustration--gallery[data-count="1"] .ill-grid{grid-template-columns:1fr;
height:clamp(7rem,17vh,10.5rem)}
.illustration--placeholder{border:.5px solid var(--color-line);
padding:clamp(1.6rem,5vh,2.6rem) var(--space-lg);text-align:center;
color:var(--color-muted);letter-spacing:var(--tracking-wide);
text-transform:uppercase;font-size:var(--text-eyebrow);line-height:2}
.illustration img[data-canon-media="media:anna-cover-anna-virtual-concierge-video"]{transform:scale(1.16)}
.logo-row img.logo--mono{filter:grayscale(1) brightness(1.15)}
.logo-caption{font-size:.72rem;color:var(--color-muted);margin:.55rem 0 0}
.degree{margin:0 0 var(--space-lg)}
.degree img{height:3.3rem;width:auto;max-width:13rem;object-fit:contain;
display:block;margin-top:.7rem;background:var(--color-text);
padding:.55rem .85rem;border-radius:2px;filter:grayscale(1)}
.press-list{list-style:none;padding:0;margin:0}
.press-list li{padding:.5rem 0}
.press-list a{color:var(--color-text);text-decoration:none;font-size:1.02rem;line-height:1.35}
.press-list a:hover{color:var(--color-accent)}
.press-meta{display:block;color:var(--color-accent);font-size:.72rem;
letter-spacing:var(--tracking-meta);text-transform:uppercase;margin-top:.15rem}
.press-why{display:block;color:var(--color-muted);font-size:var(--text-small);line-height:1.45}
.press-list--index{columns:2;column-gap:2.2rem}
.press-list--index li{break-inside:avoid;padding:.34rem 0}
.press-list--index a{font-size:.94rem}
.press-list--index .press-meta{display:inline;margin-left:.55rem}
.press-group{font-size:.8rem;letter-spacing:var(--tracking-wide);
text-transform:uppercase;color:var(--color-accent);margin:var(--space-md) 0 .2rem}
.contact-reveal{margin:var(--space-lg) 0}
.contact-reveal button{font-size:1.35rem;padding:.95rem 2.1rem}
.contact-reveal #addr a{font-size:1.35rem}
.contact-second{font-size:1.1rem;margin:0 0 var(--space-md)}
.lang-lines p{font-size:1.55rem;font-weight:var(--weight-light);margin:.35rem 0;line-height:1.3}
.lang-lines .passive{color:var(--color-muted);font-size:1.05rem}
.panel:has(.archive-index) .station-title,
.panel:has(.press-list) .station-title{font-size:clamp(1.5rem,2.4vw,1.9rem)}
@media(max-height:850px){
.station{padding-top:clamp(.8rem,2.5vh,1.6rem);padding-bottom:clamp(.8rem,2.5vh,1.6rem)}
.panel{padding:clamp(1.05rem,3vh,1.7rem) clamp(1.6rem,3.5vw,3rem)}
.panel .station-title{font-size:1.68rem;margin:0 0 .8rem}
.panel h1{font-size:2.3rem;margin:0 0 .9rem}
.panel .eyebrow{margin:0 0 .7rem}
.panel .lede{font-size:1.07rem;line-height:1.45;margin:0 0 .8rem}
.panel p{margin:0 0 .6rem}
.panel .facts li,.panel .skill-list li,.panel .journey li{padding:.3rem 0}
.panel .illustration{margin-bottom:.9rem}
.illustration--gallery .ill-grid{height:5.3rem}
.illustration--gallery[data-count="1"] .ill-grid{height:6.1rem}
.illustration--placeholder{padding:1.2rem var(--space-lg)}
.logo-row{margin-top:.8rem;gap:.7rem 1.4rem}
.logo-row img{height:1.05rem}
.degree{margin-bottom:.9rem}.degree img{height:2.1rem;margin-top:.45rem}
.press-list li{padding:.32rem 0}
.press-list--index li{padding:.11rem 0}
.press-list--index a{font-size:.85rem;line-height:1.28}
.press-group{margin:.42rem 0 .02rem}
.archive-index{margin-top:.8rem;gap:.35rem 1.6rem}
.archive-index li{font-size:.87rem}
.panel .site-footer{margin-top:1rem}
.contact-reveal{margin:.9rem 0}
.lang-lines p{font-size:1.3rem}}
@media(orientation:portrait){
.station{padding:var(--space-sm) var(--space-sm) var(--space-sm) calc(var(--space-sm) + 6.55rem)}
.panel{padding:1.05rem 1.1rem}
.panel .station-title{font-size:1.5rem;margin:0 0 .8rem}
.panel h1{font-size:2.25rem;margin:0 0 .8rem}
.panel .eyebrow{margin:0 0 .7rem;font-size:.68rem}
.panel .lede{font-size:1rem;margin:0 0 .8rem}
.panel .illustration{margin-bottom:.85rem}
.illustration--gallery .ill-grid{height:5.4rem}
.illustration--gallery[data-count="1"] .ill-grid{height:6.4rem}
.illustration figcaption{display:block;font-size:.68rem}
.press-list a{font-size:.94rem}
.press-list li{padding:.36rem 0}
.press-list--index{columns:2;column-gap:1.1rem}
.press-list--index li{padding:.11rem 0}
.press-list--index a{font-size:.72rem;line-height:1.22}
.press-list--index .press-meta{display:none}
.press-group{margin:.3rem 0 .02rem;font-size:.66rem}
.panel{padding:.92rem 1rem}
.panel .site-footer{margin-top:.65rem}
.contact-reveal button{font-size:1.12rem;padding:.8rem 1.4rem}
.contact-reveal #addr a{font-size:1.05rem;overflow-wrap:anywhere}
.lang-lines p{font-size:1.25rem}
.degree img{height:2.2rem}
.hero-grid{gap:1rem}
.panel .hero-grid img{width:5.4rem;height:5.4rem}}
@media print{
body,body.world{background:#fff;color:#000}
.panel{color:#000;padding:0 0 1.1rem}
.panel .station-title,.panel h1,.panel h2,.panel h3{color:#000}
.panel .detail,.panel .note,.panel .muted,.panel .meta,.panel .place,
.panel .when,.panel .timeline p{color:#000}
.panel .eyebrow{color:var(--color-accent)}
.panel a{color:#000;text-decoration:none}
.illustration,.logo-row,.logo-caption,.media-grid,.degree img{display:none!important}
.station{padding:0}
.print-only{display:block}
.print-only h2{font-size:1.15rem;margin:1.2rem 0 .4rem}
.print-head{border-bottom:1px solid #000;padding-bottom:.8rem;margin-bottom:1rem}}
""".replace("__GRADE__", _grade).replace("__PRINT_GOLD__", DSN.get("accent_print", ""))) if WORLD else ""

def world_js(prefix="", next_url="", prev_url="", solid=False, page="home"):
    if not WORLD:
        return ""
    cfg = json.dumps({
        "transition": BG.get("transition", {}),
        "sprite": (prefix + BG_STREET.get("sprite", "")) if (BG_SPRITE and not solid) else "",
        "frames": BG_STREET.get("frames", 60), "cols": BG_STREET.get("cols", 5),
        "fw": BG_STREET.get("frame_width", 960), "fh": BG_STREET.get("frame_height", 540),
        "stepFrames": BG_STREET.get("frames_per_step", 6),
        "presence": bg_presence(page),
        "lib": SPLAT.get("lib", "") if (SPLAT.get("enabled") and not BG_SPRITE) else "", "url": (prefix + SPLAT.get("url", "")) if (SPLAT.get("enabled") and not BG_SPRITE) else "",
        "next": next_url, "prev": prev_url,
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
  var parX = 0, parY = 0, parXT = 0, parYT = 0, dragging = false;
  var current = 0, paging = false, pageAnim = 0, wheelAcc = 0, wheelLockUntil = 0;

  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function stationY(i) { return stations[i] ? stations[i].offsetTop : 0; }

  /* v10: advance through the place. Stations are geographic points;
     forward plunges the background toward the next anchor and the card
     emerges from depth there; backward is the exact reverse. */
  var TR = CFG.transition || {};
  var anchors = TR.anchors && TR.anchors.length ? TR.anchors : [[50, 46]];
  var bgProgress = 0, plunge = 0, focalX = 50, focalY = 46;
  /* v11: one street, independent of the menu. Global step counter persisted
     across pages: forward navigation = +1 step through the frame series,
     backward = -1 step, end of series loops to the start (short fade). */
  var STEP = CFG.stepFrames || 6, FRAMES = CFG.frames || 60;
  var streetPos = 0;
  try { streetPos = parseFloat(sessionStorage.getItem('streetPos')) || 0; } catch (e) {}
  var streetFrom = streetPos, streetTo = streetPos, streetCross = false;
  function wrapFrame(f) { return ((Math.round(f) % FRAMES) + FRAMES) % FRAMES; }
  function saveStreet() {
    try { sessionStorage.setItem('streetPos', String(streetTo)); } catch (e) {}
    document.body.dataset.streetFrame = wrapFrame(streetTo);
    document.body.dataset.streetPos = streetTo;
  }
  function stepStreet(dir) {
    streetFrom = streetTo; streetTo = streetTo + dir * STEP;
    streetCross = Math.floor(streetFrom / FRAMES) !== Math.floor(streetTo / FRAMES)
      || (dir > 0 && wrapFrame(streetTo) < wrapFrame(streetFrom))
      || (dir < 0 && wrapFrame(streetTo) > wrapFrame(streetFrom));
    saveStreet();
  }
  saveStreet();
  function anchor(i) { return anchors[((i % anchors.length) + anchors.length) % anchors.length]; }
  function syncNav(best) {
    navBtns.forEach(function (b) { b.setAttribute('aria-current', +b.dataset.station === best ? 'true' : 'false'); });
    var grp = stations[best] && stations[best].dataset.group;
    document.querySelectorAll('.station-nav .nav-group2').forEach(function (el) {
      el.classList.toggle('open', el.dataset.group === grp); });
  }
  function show(i) {
    current = i;
    progress = stations.length > 1 ? i / (stations.length - 1) : 0;
    bgProgress = 0; plunge = 0; streetPos = streetTo;
    var a = anchor(i); focalX = a[0]; focalY = a[1];
    stations.forEach(function (s, j) {
      s.classList.toggle('is-current', j === i);
      s.classList.remove('is-entering', 'is-leaving');
      s.setAttribute('aria-hidden', j === i ? 'false' : 'true');
      if (panels[j]) { panels[j].style.transform = ''; panels[j].style.opacity = ''; }
    });
    document.body.classList.toggle('world-deep', i > 0);
    syncNav(i);
  }
  function onScroll() { syncNav(current); }
  document.body.classList.add('world-stage');

  function cross(dir) {
    var url = dir > 0 ? CFG.next : CFG.prev;
    if (!url) return false;
    stepStreet(dir);
    try { sessionStorage.setItem('streetAnim',
      JSON.stringify({ from: streetFrom, to: streetTo, dir: dir })); } catch (e) {}
    location.href = url;
    return true;
  }
  function goTo(i, forceDir) {
    if (paging) return;
    if (i > stations.length - 1) { cross(1); return; }
    if (i < 0) { cross(-1); return; }
    if (i === current && !forceDir) { show(i); return; }
    var from = current, dir = forceDir || (i > from ? 1 : -1);
    stepStreet(dir);
    var outS = stations[from], inS = stations[i];
    var outP = panels[from], inP = panels[i];
    var aFrom = anchor(from), aTo = anchor(i);
    var pFrom = stations.length > 1 ? from / (stations.length - 1) : 0;
    var pTo = stations.length > 1 ? i / (stations.length - 1) : 0;
    current = i; syncNav(i);
    if (window.gtag && i !== from) gtag('event', 'station_view',
      { station: (stations[i].id || '').replace('station-', ''), page_path: location.pathname });
    inS.classList.add('is-entering'); inS.setAttribute('aria-hidden', 'false');
    outS.classList.add('is-leaving'); outS.classList.remove('is-current');
    if (outP) outP.style.transformOrigin = aFrom[0] + '% ' + aFrom[1] + '%';
    if (inP) inP.style.transformOrigin = aTo[0] + '% ' + aTo[1] + '%';
    paging = true;
    var dur = reduce ? 180 : (TR.duration_ms || 620) + (Math.abs(i - from) > 1 ? 110 : 0);
    var inScale = TR.incoming_scale || 0.84, outScale = TR.outgoing_scale || 1.16;
    var t0 = performance.now();
    (function step(t) {
      var k = clamp((t - t0) / dur, 0, 1);
      var e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      bgProgress = pFrom + (pTo - pFrom) * e;
      progress = bgProgress;
      streetPos = reduce ? streetTo : streetFrom + (streetTo - streetFrom) * e;
      plunge = reduce ? 0 : Math.sin(Math.PI * e);
      focalX = aFrom[0] + (aTo[0] - aFrom[0]) * e;
      focalY = aFrom[1] + (aTo[1] - aFrom[1]) * e;
      if (reduce) {
        if (outP) outP.style.opacity = (1 - e).toFixed(3);
        if (inP) inP.style.opacity = e.toFixed(3);
      } else if (dir > 0) {
        /* forward: old card passed (grows, fades), new emerges from depth */
        if (outP) { outP.style.transform = 'translateY(' + (-22 * e).toFixed(1) + 'px) scale(' + (1 + (outScale - 1) * e).toFixed(3) + ')';
                    outP.style.opacity = (1 - e).toFixed(3); }
        if (inP) { inP.style.transform = 'translateY(' + (30 * (1 - e)).toFixed(1) + 'px) scale(' + (inScale + (1 - inScale) * e).toFixed(3) + ')';
                   inP.style.opacity = e.toFixed(3); }
      } else {
        /* backward: exact reverse — old card recedes, previous returns */
        if (outP) { outP.style.transform = 'translateY(' + (30 * e).toFixed(1) + 'px) scale(' + (1 - (1 - inScale) * e).toFixed(3) + ')';
                    outP.style.opacity = (1 - e).toFixed(3); }
        if (inP) { inP.style.transform = 'translateY(' + (-22 * (1 - e)).toFixed(1) + 'px) scale(' + (outScale - (outScale - 1) * e).toFixed(3) + ')';
                   inP.style.opacity = e.toFixed(3); }
      }
      if (k < 1) pageAnim = requestAnimationFrame(step);
      else { paging = false; wheelLockUntil = performance.now() + 160;
             streetPos = streetTo; show(i); }
    })(t0);
  }
  navBtns.forEach(function (b) { b.addEventListener('click', function () { goTo(+b.dataset.station); }); });
  /* v11: clicking any main-menu item advances one step in the street,
     wherever you are in the menu. The next page plays the step on arrival. */
  document.querySelectorAll('.station-nav a[href]').forEach(function (a) {
    if (a.target === '_blank') return;
    a.addEventListener('click', function (e) {
      if (a.getAttribute('aria-current') === 'page') {
        e.preventDefault(); goTo(0, 1); return;
      }
      stepStreet(1);
      try { sessionStorage.setItem('streetAnim',
        JSON.stringify({ from: streetFrom, to: streetTo, dir: 1 })); } catch (err) {}
    });
  });

  addEventListener('wheel', function (e) {
    if (e.ctrlKey) return; /* pinch zoom stays native */
    var dx = e.deltaX, dy = e.deltaY;
    if (e.shiftKey && Math.abs(dy) > Math.abs(dx)) dx = dy;
    if (Math.abs(dx) > Math.abs(dy) * 1.2 && Math.abs(dx) > 2) {
      e.preventDefault();
      lateralTarget = clamp(lateralTarget + dx * 0.0016, -1, 1);
      return;
    }
    if (!dy) return; /* cards never scroll: one gesture, one station */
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
  addEventListener('popstate', function () {
    var el = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
    var st = el && el.closest('.station');
    if (st && stations.indexOf(st) !== current) goTo(stations.indexOf(st));
  });
  var startAt = 0;
  if (location.hash === '#last' && stations.length) startAt = stations.length - 1;
  else if (location.hash.length > 1) {
    var el0 = document.getElementById(location.hash.slice(1));
    var st0 = el0 && el0.closest('.station');
    if (st0) startAt = stations.indexOf(st0);
  }
  show(startAt);
  (function arrive() {
    var anim = null;
    try { anim = JSON.parse(sessionStorage.getItem('streetAnim') || 'null');
          sessionStorage.removeItem('streetAnim'); } catch (e) {}
    var navType = '';
    try { navType = (performance.getEntriesByType('navigation')[0] || {}).type || ''; } catch (e) {}
    if (!anim && navType === 'back_forward') { stepStreet(-1);
      anim = { from: streetFrom, to: streetTo, dir: -1 }; }
    /* History direction tracking: bfcache restores (browser back/forward)
       do not re-run this script, so pageshow compares nav ids. */
    var navId = 0;
    try { navId = (parseInt(sessionStorage.getItem('streetNavSeq'), 10) || 0) + 1;
          sessionStorage.setItem('streetNavSeq', String(navId));
          sessionStorage.setItem('streetNavLast', String(navId));
          history.replaceState(Object.assign({}, history.state, { streetNav: navId }), '');
    } catch (e) {}
    addEventListener('pageshow', function (ev) {
      if (!ev.persisted) return;
      var id = history.state && history.state.streetNav, last = 0;
      try { last = parseInt(sessionStorage.getItem('streetNavLast'), 10) || 0;
            if (id) sessionStorage.setItem('streetNavLast', String(id)); } catch (e) {}
      if (!id || id === last) return;
      var dir = id < last ? -1 : 1;
      stepStreet(dir);
      var t0 = performance.now(), dur = reduce ? 180 : (TR.duration_ms || 620);
      (function step(t) {
        var k = clamp((t - t0) / dur, 0, 1);
        var e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
        streetPos = reduce ? streetTo : streetFrom + (streetTo - streetFrom) * e;
        plunge = reduce ? 0 : Math.sin(Math.PI * e);
        if (k < 1) requestAnimationFrame(step);
        else { streetPos = streetTo; plunge = 0; }
      })(t0);
    });
    if (!anim) return;
    streetFrom = anim.from; streetTo = anim.to; streetPos = anim.from;
    streetCross = Math.floor(anim.from / FRAMES) !== Math.floor(anim.to / FRAMES);
    saveStreet();
    var panel = panels[startAt], dur = reduce ? 180 : (TR.duration_ms || 620), t0 = performance.now();
    (function step(t) {
      var k = clamp((t - t0) / dur, 0, 1);
      var e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      streetPos = reduce ? streetTo : streetFrom + (streetTo - streetFrom) * e;
      plunge = reduce ? 0 : Math.sin(Math.PI * e);
      if (panel && !reduce) {
        var sc = anim.dir > 0 ? (TR.incoming_scale || 0.84) : (TR.outgoing_scale || 1.16);
        panel.style.transform = 'scale(' + (sc + (1 - sc) * e).toFixed(3) + ')';
        panel.style.opacity = e.toFixed(3);
      }
      if (k < 1) requestAnimationFrame(step);
      else { streetPos = streetTo; plunge = 0;
             if (panel) { panel.style.transform = ''; panel.style.opacity = ''; } }
    })(t0);
  })();

  /* Touch: swipe past the last/first station continues into the next page. */
  var touchY = null;
  addEventListener('touchstart', function (e) { touchY = e.touches[0].clientY; }, { passive: true });
  addEventListener('touchend', function (e) {
    if (touchY === null) return;
    var dy = touchY - e.changedTouches[0].clientY;
    touchY = null;
    if (Math.abs(dy) < 50) return;
    goTo(current + (dy > 0 ? 1 : -1));
  }, { passive: true });

  /* Drag on the environment = look around. No roll, pitch hard-bounded:
     the ceiling can never end up below. Gentle return to the station view. */
  var dragX = 0, dragY = 0, dragMoved = 0;
  addEventListener('pointerdown', function (e) {
    if (e.pointerType === 'touch') return; /* touch swipe advances one station */
    if (e.target.closest('.panel,.station-nav,a,button')) return;
    dragging = true; dragMoved = 0; dragX = e.clientX; dragY = e.clientY;
    document.body.classList.add('world-dragging'); e.preventDefault();
  });
  addEventListener('pointermove', function (e) {
    if (!dragging) return;
    dragMoved += Math.abs(e.clientX - dragX) + Math.abs(e.clientY - dragY);
    if (dragMoved < 4) return;
    parXT = clamp(parXT + (e.clientX - dragX) * 0.06, -18, 18);
    parYT = clamp(parYT + (e.clientY - dragY) * 0.04, -10, 10);
    dragX = e.clientX; dragY = e.clientY;
  });
  ['pointerup', 'pointercancel'].forEach(function (t) {
    addEventListener(t, function () { dragging = false; document.body.classList.remove('world-dragging'); });
  });

  /* v6: night-street video scrubbed by scroll. Cards + poster first,
     video deferred; reduced-motion / save-data / 2G keep the graded poster.
     The video never plays: paging walks it, station = segment of time. */
  var conn = navigator.connection || {};
  var slow = conn.saveData || /(^|-)2g$/.test(conn.effectiveType || '');
  var media = document.querySelector('.world-media');
  var vid = media && media.querySelector('video');
  var dispT = 0, vidReady = false, spriteReady = false, spriteImg = null, lastFrame = -1;
  var canvas = media && media.querySelector('canvas');
  function drawFrame(f) {
    if (!canvas || f === lastFrame) return; lastFrame = f;
    var dpr = Math.min(devicePixelRatio || 1, 1.5);
    var W = Math.round(innerWidth * dpr), H = Math.round(innerHeight * dpr);
    if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; lastFrame = f; }
    var sx = (f % CFG.cols) * CFG.fw, sy = Math.floor(f / CFG.cols) * CFG.fh;
    var scale = Math.max(W / CFG.fw, H / CFG.fh);
    var dw = CFG.fw * scale, dh = CFG.fh * scale;
    var dx = (W - dw) * 0.62, dy = (H - dh) * 0.5;
    canvas.getContext('2d').drawImage(spriteImg, sx, sy, CFG.fw, CFG.fh, dx, dy, dw, dh);
  }
  function targetT() { return progress * Math.max(0, (CFG.duration || 10) - 0.08); }
  function tick() {
    if (document.hidden) return;
    lateral += (lateralTarget - lateral) * 0.06;
    if (!dragging) { parXT *= 0.96; parYT *= 0.96; }
    parX += ((parXT + lateral * 14) - parX) * 0.08;
    parY += (parYT - parY) * 0.08;
    var kb = reduce ? 1.04 : 1.05 + plunge * ((CFG.transition || {}).background_plunge || 0.14);
    var driftX = 0;
    var focalTX = (50 - focalX) * 1.1 * plunge, focalTY = (46 - focalY) * 0.8 * plunge;
    if (media) media.style.transform = 'translate(' + (parX + driftX + focalTX).toFixed(1) + 'px,' + (parY + focalTY).toFixed(1) + 'px) scale(' + kb.toFixed(3) + ')';
    if (spriteReady) drawFrame(wrapFrame(streetPos));
    if (canvas && spriteReady) canvas.style.opacity =
      ((CFG.presence || 0.94) * (streetCross && plunge > 0 ? 1 - 0.55 * plunge : 1)).toFixed(3);
  }
  (function loop() { requestAnimationFrame(loop); tick(); })();
  setInterval(tick, 120); /* scrub survives rAF throttling */
  addEventListener('scroll', tick, { passive: true });
  if (slow || document.body.classList.contains('world-solid')) return;
  if (CFG.sprite) {
    var loadSprite = function () {
      spriteImg = new Image();
      spriteImg.onload = function () { spriteReady = true; lastFrame = -1; tick();
        document.body.classList.add('world-on'); };
      spriteImg.src = CFG.sprite;
    };
    if ('requestIdleCallback' in window) requestIdleCallback(loadSprite, { timeout: 2500 });
    else addEventListener('load', function () { setTimeout(loadSprite, 350); });
    return;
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

def footer_html(prefix, solid=False, page="home"):
    """Discreet footer: machine-readable detail, legal minimum, place credit."""
    credit = f"<p>{E(BG_STREET['credit'])}</p>" if (BG_SPRITE and not solid and BG_STREET.get('credit')) else ""
    return f"""<footer class="site-footer">
<p>{E(D['footer']['note'])}</p>
<nav aria-label="Machine-readable">
<a href="{prefix}llms.txt" target="_blank" rel="noopener noreferrer"><code>llms.txt</code></a>
<a href="{prefix}profile.json" target="_blank" rel="noopener noreferrer"><code>profile.json</code></a>
<a href="{prefix}portfolio.json" target="_blank" rel="noopener noreferrer"><code>portfolio.json</code></a>
<a href="{prefix}mcp/canon.json" target="_blank" rel="noopener noreferrer"><code>mcp/canon.json</code></a>
<a href="{prefix}agent-card.json" target="_blank" rel="noopener noreferrer"><code>agent-card.json</code></a>
<a href="{MCP_ENDPOINT}" target="_blank" rel="noopener noreferrer"><code>MCP endpoint</code></a>
<a href="{prefix}sitemap.xml" target="_blank" rel="noopener noreferrer"><code>sitemap.xml</code></a>
</nav>
{credit}
</footer>"""

def closing_scripts(extra_script=""):
    return f"""</main>
<script>
var revealBtn = document.getElementById('reveal');
if (revealBtn) revealBtn.addEventListener('click', function () {{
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

def site_footer(prefix, extra_script=""):
    return footer_html(prefix) + closing_scripts(extra_script)



# ---------- Canon media, formatted by default (v9) ----------
# Every media item already in the canon (project links/videos, press items,
# place photos, elsewhere links) renders through ONE card system: D9 grade,
# 16/9 thumb, discreet caption, lazy, external = new window. Duplicates and
# items without a real source URL are filtered automatically. Eloi curates
# the content properly later; this is the clean default (data.json-driven).
def media_card(url, kind, title, meta="", thumb="", prefix=""):
    img = (f'<div class="media-thumb"><img src="{E(thumb)}" alt="{E(title)}" loading="lazy" '
           f'decoding="async"></div>') if thumb else ""
    return (f'<a class="media-card" href="{E(url)}" target="_blank" '
            f'rel="noopener noreferrer">{img}<div class="media-body">'
            f'<p class="media-kind">{E(kind)}</p>'
            f'<p class="media-title">{E(title)}</p>'
            + (f'<p class="media-meta">{E(meta)}</p>' if meta else "")
            + '</div></a>')

def place_thumb(page_key, prefix=""):
    pl = BG_THUMBS.get(page_key) or {}
    return (prefix + pl["image"]) if pl.get("image") else ""

# World shell: left station menu (pages + stations), no top bar.
PAGES = [("Home", "", "home"), ("Work", "work/", "work"),
         ("Expertise", "expertise/", "expertise"), ("CV", "cv/", "cv"),
         ("Recognition", "recognition/", "recognition"), ("Press", "press/", "press"),
         ("Education", "education/", "education"), ("Contact", "contact/", "contact")]

def world_nav(prefix, page, sections, extra_sub=()):
    """3-level left menu: page -> group (project / period / type) -> stations.
    Only the group holding the current station is unfolded (JS follows scroll);
    flat pages keep a single sub level. extra_sub: (group, label, href) menu links."""
    groups = []
    for label, href, key in PAGES:
        url = prefix + href if href else (prefix or "./")
        cur = ' aria-current="page"' if key == page else ""
        group = f'<span class="nav-group"><a href="{url}"{cur}>{label}</a>'
        if key == page:
            items, open_group = [], None
            for i, sec in enumerate(sections):
                lab, grp = sec[0], (sec[4] if len(sec) > 4 else None)
                if grp and grp != open_group:
                    if open_group is not None:
                        items.append("</span></span>")
                    open_group = grp
                    items.append(f'<span class="nav-group2" data-group="{E(grp)}">'
                                 f'<button type="button" class="nav-subhead" data-station="{i}" '
                                 f'aria-current="false">{E(grp)}</button><span class="nav-subsub">')
                elif not grp and open_group is not None:
                    items.append("</span></span>"); open_group = None
                items.append(f'<button type="button" data-station="{i}" aria-current="{"true" if i == 0 else "false"}">{E(lab)}</button>')
                for egrp, elab, ehref in extra_sub:
                    if egrp == grp and (i + 1 >= len(sections) or
                                        (sections[i + 1][4] if len(sections[i + 1]) > 4 else None) != grp):
                        items.append(f'<a href="{prefix}{ehref}" target="_blank" rel="noopener noreferrer">{E(elab)}</a>')
            if open_group is not None:
                items.append("</span></span>")
            group += f'<span class="nav-sub">{"".join(items)}</span>'
        group += "</span>"
        groups.append(group)
    return (f'<nav class="station-nav" aria-label="Site and stations">'
            f'<a class="nav-brand" href="{prefix or "./"}">{E(D["name"])}</a>'
            + "".join(groups) + '</nav>')

def assemble_world(prefix, page, head, sections, next_url="", prev_url="", extra_sub=()):
    """sections: [(label, id, html, wide[, group])]. The discreet footer rides
    inside the last panel of each page."""
    body = world_nav(prefix, page, sections, extra_sub)
    for i, sec in enumerate(sections):
        label, sid, html, wide = sec[:4]
        grp = sec[4] if len(sec) > 4 else None
        cls = "panel panel--wide" if wide else "panel"
        foot = footer_html(prefix, page=page) if i == len(sections) - 1 else ""
        _ill = D.get("illustrations", {}).get("stations", {}).get(page + ":" + sid)
        if _ill and _ill.get("placeholder"):
            html = (f'<figure class="illustration illustration--placeholder">'
                    f'{E(_ill["placeholder"])}</figure>') + html
        elif _ill and _ill.get("media_refs"):
            _frames = ""
            for _ref in _ill["media_refs"]:
                _m = CANON[_ref]
                _frames += (f'<div class="ill-frame"><img src="{E(prefix + _m["file"])}" '
                            f'alt="{E(alt_for(_ref, _m))}" loading="lazy" decoding="async" '
                            f'data-canon-media="{E(_ref)}"></div>')
            _cap = _ill.get("caption", "")
            html = (f'<figure class="illustration illustration--gallery" '
                    f'data-count="{len(_ill["media_refs"])}"><div class="ill-grid">{_frames}</div>'
                    + (f'<figcaption>{E(_cap)}</figcaption>' if _cap else "")
                    + '</figure>') + html
        elif _ill and _ill.get("image"):
            _src = _ill["image"] if _ill["image"].startswith("http") else prefix + _ill["image"]
            _cap = " · ".join(x for x in [_ill.get("caption", ""), _ill.get("credit", "")] if x)
            _cls = "illustration illustration--strip" if _ill.get("layout") == "strip" else "illustration"
            html = (f'<figure class="{_cls}"><div class="ill-frame">'
                    f'<img src="{E(_src)}" alt="{E(_ill.get("caption", ""))}" loading="lazy" '
                    f'decoding="async"></div>'
                    + (f'<figcaption>{E(_cap)}</figcaption>' if _cap else "")
                    + '</figure>') + html
        _logos = D.get("logo_rows", {}).get(page + ":" + sid)
        if _logos:
            _imgs = ""
            for _ref in _logos.get("logo_refs", []):
                _l = CANON[_ref]
                _treat = {"logo:miele": "mono"}.get(_ref, _l.get("treatment", "silhouette"))
                _imgs += (f'<img class="logo--{_treat}" '
                          f'src="{E(prefix + _l["file"])}" alt="{E(_l.get("name", "Logo"))} logo" '
                          f'loading="lazy" decoding="async" data-canon-logo="{E(_ref)}">')
            _cls = "logo-row logo-row--small" if _logos.get("small") else "logo-row"
            _cap = _logos.get("caption", "")
            html = html + (f'<div class="{_cls}" aria-label="{E(_cap or "Logos")}">{_imgs}</div>'
                           + (f'<p class="logo-caption">{E(_cap)}</p>' if _cap else ""))
        gattr = f' data-group="{E(grp)}"' if grp else ""
        body += (f'<section class="station" id="station-{sid}" aria-label="{E(label)}"{gattr}>'
                 f'<div class="{cls}">{html}{foot}</div></section>\n')
    body += closing_scripts(extra_script=world_js(prefix, next_url, prev_url, page=page))
    return head + body

def page_head(title, desc, canonical, prefix, ld_obj, og_type="website", body_class="", next_href="", page="home"):
    ld = json.dumps(ld_obj, ensure_ascii=False).replace("</", "<\\/")
    head_gtm = _ga_head if GA4 else ""
    body_gtm = _ga_body if GA4 else ""
    sc = D.get("analytics", {}).get("sc_verification", "")
    body_open = f'<body class="{body_class}">' if body_class else '<body>'
    if body_class.startswith('world') and 'world-solid' not in body_class and BG_SPRITE:
        world_host = ('<div class="world-bg" id="world-bg" aria-hidden="true"><div class="world-media" '
                      f'style="--bg-presence:{bg_presence(page)}">'
                      f'<img src="{prefix}{BG_STREET["poster"]}" alt="" decoding="async" '
                      f'fetchpriority="low" style="opacity:{bg_presence(page)}">'
                      '<canvas></canvas>'
                      '</div></div><div class="world-veil" aria-hidden="true"></div>')
    elif body_class.startswith('world'):
        world_host = ('<div class="world-bg" id="world-bg" aria-hidden="true"></div>'
                      '<div class="world-veil" aria-hidden="true"></div>')
    else:
        world_host = ''
    sc_meta = f'<meta name="google-site-verification" content="{E(sc)}">\n' if sc else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="author" content="{E(D['name'])}">
<meta name="robots" content="index, follow">
<meta name="keywords" content="{E(', '.join(D['keywords']))}">
<meta name="theme-color" content="{E(D['design']['color']['dark']['bg'])}">
{sc_meta}<link rel="canonical" href="{canonical}">
<link rel="icon" href="{prefix}eloi.jpg" type="image/jpeg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@300..700&display=swap">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{IMG}">
<meta property="og:image:alt" content="Portrait of {E(D['name'])}">
<meta property="og:site_name" content="{E(D['name'])}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{IMG}">
<link rel="alternate" type="application/json" href="{D['url']}profile.json" title="Machine-readable profile (schema.org Person)">
<link rel="alternate" type="application/json" href="{D['url']}portfolio.json" title="Machine-readable portfolio">
<link rel="alternate" type="text/plain" href="{D['url']}llms.txt" title="llms.txt for AI agents">
<link rel="alternate" type="application/json" href="{D['url']}design-tokens.json" title="Design tokens">
<script type="application/ld+json">{ld}</script>
{head_gtm}<link rel="stylesheet" href="{prefix}assets/site.css">
{('<link rel="prefetch" href="' + next_href + '">') if next_href else ''}
</head>
{body_open}
{body_gtm}{world_host}<main>
"""

def breadcrumb(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                 "name": name, "item": url}
                                for i, (name, url) in enumerate(items)]}

person = {
    "@context": "https://schema.org", "@type": "Person",
    "name": D["name"], "jobTitle": D["title"], "description": D["summary"],
    "url": D["url"], "image": IMG, "mainEntityOfPage": D["url"],
    "address": {"@type": "PostalAddress", "addressLocality": "New York",
                "addressRegion": "NY", "addressCountry": "US"},
    "knowsLanguage": ["fr", "en"], "nationality": "Belgian",
    "hasOccupation": {"@type": "Occupation", "name": D["title"], "occupationLocation": {"@type": "City", "name": "New York"}},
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
    "x-pages": {"home": D["url"], "work": D["url"] + "work/", "press": D["url"] + "press/", "cv": D["url"] + "cv/", "expertise": D["url"] + "expertise/", "recognition": D["url"] + "recognition/", "education": D["url"] + "education/", "contact": D["url"] + "contact/"},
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
    "education": D["education"], "press": D.get("press", []),
    "portfolio": {"title": D["portfolio"]["title"], "headline": D["portfolio"]["headline"],
                  "intro": D["portfolio"]["intro"], "note": D["portfolio"]["note"],
                  "projects": D["portfolio"]["projects"]},
    "links": D["links"], "representative": D["representative"],
    "disclosure": D["disclosure"], "contact": {**D["contact"], "mcp": MCP_ENDPOINT},
    "machine": {"profile": D["url"] + "profile.json", "portfolio": D["url"] + "portfolio.json",
                "llms": D["url"] + "llms.txt", "agentCard": D["url"] + "agent-card.json",
                "agentCardWellKnown": D["url"] + ".well-known/agent-card.json",
                "canon": D["url"] + "mcp/canon.json", "mcp": MCP_ENDPOINT},
}
(HERE / "mcp").mkdir(exist_ok=True)
(HERE / "mcp" / "canon.json").write_text(json.dumps(canon, indent=2, ensure_ascii=False) + "\n")

# ---------- A2A Agent Card (v0.3) ----------
card = {
    "name": "Eloi Gerard",
    "description": (f"Personal agent endpoint for {D['name']}, {D['title']}, "
                    f"based in New York. {D['summary']} This is an automated public "
                    "endpoint, not a live agent, and it does not store, forward or read "
                    "messages — discovery only. " + D["representative"]["role"] +
                    " Reach the full structured career + portfolio detail through the "
                    "MCP server or the canon resource below."),
    "url": D["contact"]["a2a"], "version": "2.6.0", "protocolVersion": "0.3",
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
_card_text = json.dumps(card, indent=2, ensure_ascii=False) + "\n"
(HERE / "agent-card.json").write_text(_card_text)
(HERE / ".well-known").mkdir(exist_ok=True)
(HERE / ".well-known" / "agent-card.json").write_text(_card_text)
(HERE / ".nojekyll").write_text("")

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
- Agent card (A2A): {D['url']}.well-known/agent-card.json (same card at {D['url']}agent-card.json)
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

Pages: home {D['url']} · work {D['url']}work/ · expertise {D['url']}expertise/ · CV {D['url']}cv/ · recognition {D['url']}recognition/ · press {D['url']}press/ · education {D['url']}education/ · contact {D['url']}contact/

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
- [.well-known/agent-card.json]({D['url']}.well-known/agent-card.json): A2A Agent Card v0.3 (standard discovery; identical copy at [agent-card.json]({D['url']}agent-card.json))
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
    f"<url><loc>{D['url']}press/</loc><changefreq>monthly</changefreq><priority>0.8</priority></url>\n"
    f"<url><loc>{D['url']}expertise/</loc><changefreq>monthly</changefreq><priority>0.8</priority></url>\n"
    f"<url><loc>{D['url']}recognition/</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>\n"
    f"<url><loc>{D['url']}education/</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>\n"
    f"<url><loc>{D['url']}contact/</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>\n"
    "</urlset>\n")
(HERE / "robots.txt").write_text(
    "User-agent: *\nAllow: /\n\n"
    f"# For AI agents: {D['url']}llms.txt, {D['url']}profile.json, MCP {MCP_ENDPOINT}\n"
    f"Sitemap: {D['url']}sitemap.xml\n")
(HERE / "404.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found — {E(D['name'])}</title>
<meta name="robots" content="noindex">
<link rel="stylesheet" href="/assets/site.css">
</head><body><main>
<p class="eyebrow">{E(D['title'])} · New York</p>
<h1>Page not found</h1>
<p class="lede">This address does not exist on eloigerard.github.io.</p>
<p><a href="/">Home</a> · <a href="/work/">Work</a> · <a href="/cv/">CV</a> · <a href="/contact/">Contact</a></p>
</main></body></html>
""")


exp_html = "\n".join(
    f'<li><div class="when">{E(e["period"])}<span>{E(e["place"])}</span></div>'
    f'<div><h3>{E(e["role"])}</h3><p>{E(e["detail"])}</p></div></li>'
    for e in D["experience"])
skills_html = "\n".join(
    f'<article class="card"><h3>{E(s["name"])}</h3><p>{E(s["description"])}</p></article>'
    for s in D["skills"])
links_html = "\n".join(
    f'<li><a href="{E(l["url"])}" target="_blank" rel="me noopener noreferrer">{E(l["label"])}</a></li>'
    for l in D["links"])
about_html = "\n".join(f"<p>{E(p)}</p>" for p in D["about"])
ld = json.dumps(person, ensure_ascii=False).replace("</", "<\\/")

work_index = "\n".join(
    f'<li><span class="n">{p["index"]}</span>'
    f'<span class="t">{E(p["title"])}</span><span class="s">'
    + ("Flagship case study · " if p.get("tier") == "flagship" else "")
    + f'{E(p["subtitle"])} · {E(p["period"])}</span></li>'
    for p in D["portfolio"]["projects"])
highlights_html = "\n".join(f"<li>{E(h)}</li>" for h in D["highlights"])
flagship = next(p for p in D["portfolio"]["projects"] if p.get("tier") == "flagship")
if MCP_ENDPOINT:
    mcp_line = f'<a href="{E(MCP_ENDPOINT)}"><code>MCP endpoint</code></a> — Streamable HTTP, read-only'
else:
    mcp_line = ('<a href="https://github.com/eloigerard/eloigerard.github.io/tree/main/mcp" target="_blank" rel="noopener noreferrer">'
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
<div class="section-head"><h2 id="work">Selected work</h2></div>
<p class="measure">{E(D["portfolio"]["headline"])} One flagship case study, four supporting
projects, one through-line: people in the same place, a story anchored to that place, and
technology that knows when to appear.</p>
<ol class="plain-index">
{work_index}
</ol>
</section>

<section class="block" aria-labelledby="highlights">
<div class="section-head"><h2 id="highlights">Highlights</h2></div>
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
<p class="muted">Machine-readable profile for agents and AI: <a href="llms.txt" target="_blank" rel="noopener noreferrer"><code>llms.txt</code></a> · <a href="mcp/canon.json" target="_blank" rel="noopener noreferrer"><code>mcp/canon.json</code></a> · {mcp_line}.</p>
</section>
""" + site_footer("")

journey_html = "\n".join(
    f'<li><p class="meta">{E(j["period"])}</p><h3>{E(j["place"])}</h3><p>{E(j["text"])}</p></li>'
    for j in D["journey"])
now_points = "\n".join(f"<li>{E(x)}</li>" for x in D["now"]["points"])
affil_html = "\n".join(
    f"<li><strong>{E(a['name'])}</strong> — {E(a['detail'])}</li>" for a in D["affiliations"])
recog_html = "\n".join(f"<li>{E(r)}</li>" for r in D["recognition"])

# World home: one idea per station, cards never scroll, menu-only navigation (v4).
SC = D.get("site_copy", {})
field_html = "\n".join(f"<li>{E(x)}</li>" for x in SC.get("field_points", []))
journey_short_html = "\n".join(
    f'<li><p class="meta">{E(j["period"])}</p><h3>{E(j["place"])}</h3>'
    f'<p class="detail">{E(line)}</p></li>'
    for j, line in zip(D["journey"], SC.get("journey_lines", [])))
about_short_html = "\n".join(f"<p>{E(p)}</p>" for p in SC.get("about", []))
expertise_html = "\n".join(
    f'<li><h3>{E(s["name"])}</h3><p>{E(SC.get("expertise_short", {}).get(s["id"], s["description"]))}</p></li>'
    for s in D["skills"])
work_plain_index = "\n".join(
    f'<li><span class="n">{p["index"]}</span><span class="t">{E(p["title"].split(":")[0])}</span>'
    f'<span class="s">{E(p["subtitle"])} · {E(p["period"])}</span></li>'
    for p in D["portfolio"]["projects"])
proof_html = "\n".join(f"<li>{E(x)}</li>" for x in D.get("selected_proof", []))
pov_html = "\n".join(f"<p>{E(x)}</p>" for x in D.get("point_of_view", []))
# v13 (Eloi 2026-12-31): Home = 6 stations, validated structure.
home_sections = [
    ("Identity", "identity", f"""
<section class="page-hero hero-grid">
<div>
<p class="eyebrow"><span class="eyebrow-line">Creative Technologist — XR, smart glasses</span><span class="eyebrow-line">&amp; AI agents · New York</span></p>
<h1>{E(D['name'])}</h1>
<p class="lede">{E(D["portfolio"]["headline"])}</p>
<p class="detail">Experiences for people in the same place, augmented by place-anchored media, live voice and personal AI agents.</p>
</div>
<img src="eloi.jpg" alt="Portrait of Eloi Gerard" width="160" height="160">
</section>""", False),
    ("Now", "now", f"""
<p class="eyebrow">Now · Flagship case study · New York · {E(flagship['period'])}</p>
<h2 class="station-title">Immersia</h2>
<p class="subtitle">{E(flagship['subtitle'])}</p>
<p class="lede">{E(SC.get('now_text', D['now']['text']))}</p>
<ul class="facts">
{field_html}
</ul>""", False),
    ("Selected proof", "selected-proof", f"""
<p class="eyebrow">Selected proof</p>
<h2 class="station-title">Proof, dated</h2>
<ul class="facts">
{proof_html}
</ul>""", False),
    ("Journey", "journey", f"""
<p class="eyebrow">Journey</p>
<h2 class="station-title">Brussels, Shanghai,<br>Los Angeles, New York</h2>
<ol class="journey">
{journey_short_html}
</ol>""", False),
    ("Point of view", "point-of-view", f"""
<p class="eyebrow">Point of view</p>
<h2 class="station-title">A guide, augmented</h2>
<div class="lede">
{pov_html}
</div>""", False),
]
world_index = assemble_world("", "home",
    page_head(f"{D['name']} — {D['title']}", D["seo"]["home"], D["url"], "", person, "profile",
              body_class="world", next_href="work/", page="home"), home_sections,
    next_url="work/")
index = world_index if WORLD else flat_index
(HERE / "index.html").write_text(index)

cv_head_flat = page_head(f"{D['name']} — CV", DESC, D["url"] + "cv/", "../", person, "profile")
def exp_station(items):
    return "\n".join(
        f'<li><div class="when">{E(e["period"])}<span>{E(e["place"])}</span></div>'
        f'<div><h3>{E(e["role"])}</h3><p class="detail">{E(first_sentence(e["detail"]))}</p></div></li>'
        for e in items)
# v13: CV = positions only, 3 city-period stations + print station.
# Hong Kong is not a period: Made in My Street sits inside the Asia period.
_cv_periods = [
    ("New York / Los Angeles", "period-new-york-los-angeles", "2021 to today",
     [e for e in D["experience"] if e["place"] in ("New York", "Los Angeles")]),
    ("Shanghai", "period-shanghai", "2012 to 2021",
     [e for e in D["experience"] if e["place"] in ("Shanghai", "Asia")]),
    ("Brussels", "period-brussels", "2004 to 2012",
     [e for e in D["experience"] if e["place"] == "Brussels"]),
]
cv_sections = []
for _n, (_city, _sid, _span, _items) in enumerate(_cv_periods):
    _rows = "\n".join(
        f'<li><div class="when">{E(e["period"])}<span>{E(e["place"])}</span></div>'
        f'<div><h3>{E(e["role"])}</h3><p class="detail">{E(first_sentence(e["detail"]))}</p></div></li>'
        for e in _items)
    cv_sections.append((_city, _sid, f"""
<p class="eyebrow">CV · positions · {E(_span)}</p>
<{"h1" if _n == 0 else "h2"} class="station-title">{E(_city)}</{"h1" if _n == 0 else "h2"}>
<ol class="index">{_rows}</ol>""", True, "Positions"))
cv_sections.append(("Print CV", "print", f"""
<section class="page-hero page-hero--interior">
<p class="eyebrow">Curriculum vitae · print</p>
<h2 class="station-title">{E(D['name'])}</h2>
<p class="lede">{E(D['title'])}.</p>
<p class="place">New York · Brussels, Shanghai, Los Angeles, New York</p>
<p class="detail">{E(D['languages'])}</p>
<p class="detail">Print this page for the complete CV on white, portfolio and
contact included. LinkedIn is the canonical professional profile.</p>
<p class="links"><a href="{E(D['contact']['linkedin'])}" target="_blank" rel="me noopener noreferrer">LinkedIn, eloigerard ↗</a></p>
</section>""", False, "Positions"))
_print_extra = f"""
<div class="print-only">
<div class="print-head">
<h2>{E(D['name'])} — {E(D['title'])}</h2>
<p>New York · Portfolio: eloigerard.github.io/work/ · Contact: eloigerard.github.io/contact/ (email reveal) · LinkedIn: linkedin.com/in/eloigerard</p>
</div>
<h2>Expertise</h2>
<ul>{''.join(f"<li><strong>{E(s['name'])}</strong> — {E(s['description'])}</li>" for s in D['skills'])}</ul>
<h2>Affiliations &amp; recognition</h2>
<ul>{''.join(f"<li><strong>{E(a['name'])}</strong> — {E(a['detail'])}</li>" for a in D['affiliations'])}
{''.join(f"<li>{E(r)}</li>" for r in D['recognition'])}</ul>
<h2>Education</h2>
<ul>{''.join(f"<li><strong>{E(e['name'])}</strong> — {E(e['detail'])}</li>" for e in D['education'])}</ul>
<p><strong>Languages.</strong> {E(D['languages'])}</p>
</div>"""
_lab, _sid, _html, _wide, _grp = cv_sections[-1]
cv_sections[-1] = (_lab, _sid, _html + _print_extra, _wide, _grp)
if WORLD:
    cv = assemble_world("../", "cv",
        page_head(f"{D['name']} — CV", D["seo"]["cv"], D["url"] + "cv/", "../",
                  [person, breadcrumb([("Home", D["url"]), ("CV", D["url"] + "cv/")])],
                  "profile", body_class="world", next_href="../recognition/", page="cv"), cv_sections,
        next_url="../recognition/", prev_url="../expertise/#last")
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

# v4: each project = two short stations (the work, then problem/decision/built).
# No internal links in cards: external links only; the left menu navigates.
projects_html = ""
project_sections = []
# v13 (Eloi 2026-12-31): Work = overview, Immersia in 5 sub-stations,
# 4 supporting projects in 1 station each, archive in 4 era stations.
for p in PF["projects"]:
    built = "\n".join(f"<li>{E(b)}</li>" for b in p["built"])
    links = "".join(f'<a href="{E(l["url"])}" target="_blank" rel="noopener noreferrer">{E(l["label"])} ↗</a>' for l in p["links"])
    tier = p.get("tier", "supporting")
    short = p["title"].split(":")[0].replace("The Drift King", "Drift King")
    if p.get("video"):
        _media = (f'<figure><iframe class="video-embed" loading="lazy" allowfullscreen '
                  f'referrerpolicy="strict-origin-when-cross-origin" '
                  f'src="https://www.youtube-nocookie.com/embed/{p["video"]["youtube"]}" '
                  f'title="{E(p["video"]["title"])}"></iframe>'
                  f'<figcaption>{E(p["video"]["title"])} (YouTube).</figcaption></figure>')
    else:
        _media = (f'<figure>{motif_svg(p["motif"])}'
                  f'<figcaption>System diagram, not a photograph, {E(p["kind"])}.</figcaption></figure>')
    projects_html += f"""
<article class="project project--{tier}" id="{p['id']}">
<p class="tier">{"Flagship case study" if tier == "flagship" else "Supporting work"}</p>
<p class="meta">{p['index']} · {E(p['period'])} · {E(p['place'])}</p>
<h2>{E(p['title'])}</h2>
<p class="subtitle">{E(p['subtitle'])}</p>
<p class="role">{E(p['role'])}</p>
<p class="lede">{E(p['summary'])}</p>
{_media}
<p><strong>The problem.</strong> {E(p['problem'])}</p>
<p><strong>The decision.</strong> {E(p['decision'])}</p>
<ul class="facts">{built}</ul>
<p class="status">{E(p['status'])}</p>
<p class="links">{links}</p>
</article>"""
    if tier == "flagship":
        _surfaces = "\n".join(f'<li><h3>{E(x["name"])}</h3><p>{E(x["detail"])}</p></li>' for x in p["surfaces"])
        _principles = "\n".join(f'<li><h3>{E(x["name"])}</h3><p>{E(first_sentence(x["detail"]))}</p></li>' for x in p["principles"])
        project_sections += [
            ("Problem", "immersia-problem", f"""
<article class="project project--flagship" id="{p['id']}">
<p class="eyebrow">Immersia · flagship case study · {E(p['period'])} · {E(p['place'])}</p>
<h2 class="station-title">The problem</h2>
<p class="role">{E(p['role'])}</p>
<p class="lede">{E(p['summary'])}</p>
<p><strong>The problem.</strong> {E(p['problem'])}</p>
</article>""", False, "Immersia"),
            ("Surfaces", "immersia-surfaces", f"""
<p class="eyebrow">Immersia · surfaces</p>
<h2 class="station-title">Guide, guest phone, glasses, agent</h2>
<ul class="skill-list">{_surfaces}</ul>""", True, "Immersia"),
            ("Decisions", "immersia-decisions", f"""
<p class="eyebrow">Immersia · decisions</p>
<h2 class="station-title">Design around the host</h2>
<p class="lede"><strong>The decision.</strong> {E(p['decision'])}</p>
<ul class="skill-list">{_principles}</ul>""", True, "Immersia"),
            ("In the field", "immersia-field", f"""
<p class="eyebrow">Immersia · in the field</p>
<h2 class="station-title">City Layer Tours is the test bed</h2>
<p class="lede">Real guided groups on real streets in New York, classic and
smart-glasses versions. City Layer Tours is the field brand inside Immersia,
where the product meets its public.</p>
<ul class="facts">
<li>4.8/5 from 107 reviews as of 3 December 2026</li>
<li>33 stops, 33 synchronised scenes, calibrated to the exact filming locations</li>
<li>Smart-glasses version: early, small-scale, very experimental</li>
</ul>
<p class="links"><a href="https://www.citylayertours.com/" target="_blank" rel="noopener noreferrer">City Layer Tours ↗</a></p>""", False, "Immersia"),
            ("Status and proof", "immersia-status", f"""
<p class="eyebrow">Immersia · status and proof</p>
<h2 class="station-title">Status, honestly</h2>
<p class="lede">{E(p['status'])}</p>
<ul class="facts">{"".join(f"<li>{E(b)}</li>" for b in p["built"][:4])}</ul>
<p class="links">{links}</p>""", True, "Immersia"),
        ]
    else:
        project_sections.append((short, p["id"], f"""
<article class="project project--supporting" id="{p['id']}">
<p class="eyebrow">Supporting work · {E(p['period'])} · {E(p['place'])}</p>
<h2 class="station-title">{E(p['title'])}</h2>
<p class="subtitle">{E(p['subtitle'])}</p>
<p class="role">My role: {E(p['role'])}</p>
<p><strong>Problem.</strong> {E(first_sentence(p['problem']))}</p>
<p><strong>Decision.</strong> {E(first_sentence(p['decision']))}</p>
<p><strong>Proof.</strong> {E(p['status'])}</p>
<p class="links">{links}</p>
</article>""", False, "Supporting work"))
for _era in D.get("archive", []):
    _rows = "".join(
        f'<li><a href="{E(_it["url"])}" target="_blank" rel="noopener noreferrer">{E(_it["title"])} ↗</a>'
        f'<span class="s">{E(_it["meta"])}</span></li>' if _it.get("url") else
        f'<li>{E(_it["title"])}<span class="s">{E(_it["meta"])}</span></li>'
        for _it in _era["items"])
    project_sections.append((_era["label"], _era["id"], f"""
<p class="eyebrow">Work · archive</p>
<h2 class="station-title">{E(_era['title'])}</h2>
<p class="detail">{E(_era['note'])}</p>
<ul class="archive-index">{_rows}</ul>""", True, "Archive"))
_clients = " · ".join(D.get("clients", []))
work_sections = [
    ("Work", "work", f"""
<section class="page-hero page-hero--interior">
<p class="eyebrow">{E(PF['title'])}</p>
<h1>{E(PF['headline'])}</h1>
<ol class="plain-index">
{work_plain_index}
</ol>
</section>""", True),
] + project_sections
if WORLD:
    # Immersia case study is reached from the left menu only (after its stations).
    work_html = assemble_world("../", "work",
        page_head(f"{D['name']} — {PF['title']}: {PF['headline']}", D["seo"]["work"], WORK_URL, "../",
                  [portfolio_ld, breadcrumb([("Home", D["url"]), ("Work", WORK_URL)])],
                  body_class="world", next_href="../expertise/", page="work"), work_sections,
        next_url="../expertise/", prev_url="../#last",
        extra_sub=[("Immersia", "Case study", "work/immersia/")])
else:
    work_html = work_head(f"{D['name']} — {PF['title']}: {PF['headline']}", PF["intro"], WORK_URL, portfolio_ld) + f"""
<section class="page-hero page-hero--interior">
<p class="eyebrow">{E(PF['title'])}</p>
<h1>{E(PF['headline'])}</h1>
<p class="lede">{E(PF['intro'])}</p>
<p class="note">{E(PF['note'])}</p>
</section>
{projects_html}
<p class="muted">Machine-readable: <a href="{D['url']}portfolio.json" target="_blank" rel="noopener noreferrer"><code>portfolio.json</code></a> ·
<a href="{D['url']}work.md" target="_blank" rel="noopener noreferrer"><code>work.md</code></a> — same facts.</p>
""" + site_footer("../")
(HERE / "work").mkdir(exist_ok=True)
(HERE / "work" / "index.html").write_text(work_html)

# Immersia deep case
im = PF["projects"][0]
surfaces_html = "\n".join(
    f'<li><h3>{E(s["name"])}</h3><p>{E(s["detail"])}</p></li>'
    for s in im["surfaces"])
principles_html = "\n".join(
    f'<li><h3>{E(s["name"])}</h3><p>{E(s["detail"])}</p></li>'
    for s in im["principles"])
built_html = "\n".join(f"<li>{E(b)}</li>" for b in im["built"])
links_html = "".join(f'<a href="{E(l["url"])}" target="_blank" rel="noopener noreferrer">{E(l["label"])} ↗</a>' for l in im["links"])
im_ld = {"@context": "https://schema.org", **project_ld(im), "url": WORK_URL + "immersia/"}
im_sections = [
    ("Immersia", "immersia", f"""
<section class="page-hero page-hero--interior">
<p class="eyebrow">Work · Case study · {E(im['period'])} · {E(im['place'])}</p>
<h1>Immersia</h1>
<p class="lede">{E(im['summary'])}</p>
<p class="role">{E(im['role'])} · {E(im['kind'])}</p>
</section>
<figure>{motif_svg('rings')}<figcaption>One shared moment, four surfaces. The guide conducts; the place remains the main screen.</figcaption></figure>""", False, "Immersia"),
    ("Decision", "problem", f"""
<p class="eyebrow">Immersia · the decision</p>
<h2 class="station-title">Problem, then decision</h2>
<p><strong>The problem.</strong> {E(im['problem'])}</p>
<p><strong>The decision.</strong> {E(im['decision'])}</p>""", False, "Immersia"),
    ("Surfaces", "surfaces", f"""
<p class="eyebrow">Immersia · surfaces</p>
<h2 class="station-title">Four surfaces, one attention</h2>
<ul class="skill-list">{surfaces_html}</ul>""", False, "Immersia"),
    ("Principles", "principles", f"""
<p class="eyebrow">Immersia · principles</p>
<h2 class="station-title">Design principles</h2>
<ul class="skill-list">{principles_html}</ul>""", False, "Immersia"),
    ("Built", "built", f"""
<p class="eyebrow">Immersia · built</p>
<h2 class="station-title">What is built</h2>
<ul class="facts">{built_html}</ul>""", False, "Immersia"),
    ("Status", "status", f"""
<p class="eyebrow">Immersia · status</p>
<h2 class="station-title">Status, honestly</h2>
<p class="lede">{E(im['status'])}</p>
<p class="detail">City Layer Tours is the New York field brand inside Immersia: real guided
groups on real streets are the test bed, smart-glasses early access included, at a very
experimental stage.</p>
<p class="links">{links_html}</p>""", False, "Immersia"),
    ("Media", "media", f"""
<p class="eyebrow">Immersia · media</p>
<h2 class="station-title">Watch, read, visit</h2>
<div class="media-grid">
{media_card("https://getimmersia.com/", "Product", "Immersia", "getimmersia.com", "../../" + place_thumb("home"))}
{media_card("https://www.citylayertours.com/", "Field brand", "City Layer Tours", "citylayertours.com", "../../" + place_thumb("contact"))}
{media_card("https://citylayertours.com/reviews", "Field proof · 2026", "Guest reviews, 4.8/5, 107 reviews", "citylayertours.com", "../../" + place_thumb("expertise"))}
</div>""", True, "Immersia"),
]
if WORLD:
    immersia_html = assemble_world("../../", "work",
        page_head(f"Immersia — case study · {D['name']}", D["seo"]["immersia"],
                  WORK_URL + "immersia/", "../../",
                  [im_ld, breadcrumb([("Home", D["url"]), ("Work", WORK_URL),
                                      ("Immersia", WORK_URL + "immersia/")])],
                  body_class="world", next_href="../../expertise/", page="work"), im_sections,
        next_url="../../expertise/", prev_url="../#last")
else:
    immersia_html = work_head(f"Immersia — case study · {D['name']}", im["summary"],
                               WORK_URL + "immersia/", im_ld, "../../") + "".join(
        html for _l, _i, html, _w in im_sections) + site_footer("../../")
(HERE / "work" / "immersia").mkdir(exist_ok=True)
(HERE / "work" / "immersia" / "index.html").write_text(immersia_html)


# ---------- Press / Expertise / Recognition / Education (v5 main menu) ----------
def simple_page(key, title, desc, sections, next_url, prev_url, ld_extra=None):
    url = D["url"] + key + "/"
    ld = [person, breadcrumb([("Home", D["url"]), (title, url)])] + (ld_extra or [])
    if WORLD:
        html = assemble_world("../", key,
            page_head(f"{D['name']} — {title}", desc, url, "../", ld, "profile",
                      body_class="world", next_href=next_url, page=key), sections,
            next_url=next_url, prev_url=prev_url)
    else:
        html = page_head(f"{D['name']} — {title}", desc, url, "../", ld, "profile") \
            + site_header("../", key) + "".join(
                f'<section class="block">{s[2]}</section>' for s in sections) + site_footer("../")
    (HERE / key).mkdir(exist_ok=True)
    (HERE / key / "index.html").write_text(html)
    return html

def _press_row(_p, why=True):
    _meta = _p["source"] + (" \u00b7 " + _p["date"] if why else "")
    return (f'<li><a href="{E(_p["url"])}" target="_blank" rel="noopener noreferrer">'
            f'{E(_p["title"])} \u2197</a>'
            f'<span class="press-meta">{E(_meta)}</span>'
            + (f'<span class="press-why">{E(_p["text"])}</span>' if why else "")
            + '</li>')
def _press_station(label, sid, title, intro, group):
    _tag = "h1" if sid == "featured" else "h2"
    _items = [_p for _p in D.get("press", []) if _p["group"] == group]
    if sid == "coverage":
        _body, _seen = "", []
        for _p in _items:
            if _p["work"] not in _seen:
                _seen.append(_p["work"])
                _body += f'<h3 class="press-group">{E(_p["work"])}</h3>'
            _body += f'<ul class="press-list">{_press_row(_p)}</ul>'
    else:
        _body = '<ul class="press-list">' + "".join(_press_row(_p) for _p in _items) + '</ul>'
    return (label, sid, f"""
<p class="eyebrow">Press \u00b7 {E(label.lower())}</p>
<{_tag} class="station-title">{E(title)}</{_tag}>
{_body}""", True)
def _all_press_body():
    _body, _seen = "", []
    for _p in D.get("press", []):
        if _p["work"] not in _seen:
            _seen.append(_p["work"])
            _body += f'<h3 class="press-group">{E(_p["work"])}</h3><ul class="press-list press-list--index">'
            _body += "".join(_press_row(_q, why=False) for _q in D["press"] if _q["work"] == _p["work"])
            _body += '</ul>'
    return _body
press_sections = [
    _press_station("Featured", "featured", "Featured press", "", "Featured"),
    _press_station("Interviews", "interviews", "Interviews and podcasts", "", "Interviews and podcasts"),
    _press_station("Coverage", "coverage", "Coverage by work", "", "Coverage by work"),
    ("Talks", "talks", f"""
<p class="eyebrow">Press \u00b7 talks and panels</p>
<h2 class="station-title">Talks and panels</h2>
<ul class="facts">
{''.join(f"<li>{E(t)}</li>" for t in D.get("talks", []))}
</ul>""", False),
    ("All press", "all-press", f"""
<p class="eyebrow">Press \u00b7 index</p>
<h2 class="station-title">All press, by work</h2>
{_all_press_body()}""", True),
]
press_ld = {"@context": "https://schema.org", "@type": "ItemList",
            "name": f"{D['name']} — Press", "url": D["url"] + "press/",
            "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                 "item": {"@type": "Article", "headline": p["title"],
                                          "url": p["url"], "publisher": p["source"]}}
                                for i, p in enumerate(D.get("press", []))]}
simple_page("press", "Press", D["seo"]["press"], press_sections,
            "../education/", "../recognition/#last", [press_ld])

# v13: Expertise = 5 stations, claim + proof + tools, no keyword soup.
expertise_sections = []
for _i, _s in enumerate(D["skills"]):
    _tag = "h1" if _i == 0 else "h2"
    expertise_sections.append((_s["name"].split(" and ")[0], "exp-" + _s["id"], f"""
<p class="eyebrow">Expertise</p>
<{_tag} class="station-title">{E(_s['name'])}</{_tag}>
<p class="lede">{E(_s['description'])}</p>
<p class="detail"><strong>Proof.</strong> {E(_s.get('proof', ''))}</p>
<p class="meta">{E(_s.get('tools', ''))}</p>""", False))
simple_page("expertise", "Expertise", D["seo"]["expertise"], expertise_sections,
            "../cv/", "../work/#last")

# v13: Recognition = 5 stations.
recognition_sections = [
    ("Television Academy", "tv-academy", """
<p class="eyebrow">Recognition · affiliation</p>
<h1 class="station-title">Television Academy</h1>
<p class="lede">Voting member, Interactive Media peer group: the Emmys' home for
interactive and immersive work.</p>""", False),
    ("XR-Story", "xr-story", """
<p class="eyebrow">Recognition · affiliation</p>
<h2 class="station-title">XR-Story</h2>
<p class="lede">Founder (2018) of a community of 500 XR professionals (count seen
23 December 2026), connecting China's XR scene with the world, largely on WeChat.</p>""", False),
    ("Awards", "awards", f"""
<p class="eyebrow">Recognition · awards and selections</p>
<h2 class="station-title">Awards and selections</h2>
<ul class="facts">
{''.join(f"<li>{E(r)}</li>" for r in D['recognition'])}
</ul>""", False),
    ("Jury and mentoring", "jury-mentoring", f"""
<p class="eyebrow">Recognition · jury and mentoring</p>
<h2 class="station-title">Jury and mentoring</h2>
<ul class="facts">
{''.join(f"<li>{E(j)}</li>" for j in D.get("jury_mentoring", []))}
</ul>""", False),
    ("Testimonials", "testimonials", f"""
<p class="eyebrow">Recognition · testimonials</p>
<h2 class="station-title">In their words</h2>
{''.join(f'<p class="detail">“{E(t["quote"])}”</p><p class="meta">{E(t["author"])} · <a href="{E(t["url"])}" target="_blank" rel="noopener noreferrer">source ↗</a></p>' for t in D.get("testimonials", []))}
""", True),
]
simple_page("recognition", "Recognition", D["seo"]["recognition"], recognition_sections,
            "../press/", "../cv/#last")

# v16: Education = 2 stations; institution logos large, under each degree;
# Languages merged as a typographic station half.
education_sections = [
    ("Degrees", "degrees", f"""
<p class="eyebrow">Education \u00b7 degrees</p>
<h1 class="station-title">Business and economics, Belgium</h1>
<div class="degree"><p><strong>Universit\u00e9 de Namur.</strong> Master of Arts, Business Administration and Management (2002-2004)</p>
<img src="../assets/logos/universite-de-namur.svg" alt="Universit\u00e9 de Namur logo" loading="lazy" decoding="async" data-canon-logo="logo:universite-de-namur"></div>
<div class="degree"><p><strong>UCLouvain Saint-Louis Bruxelles.</strong> Bachelor of Arts, Economics (2000-2002)</p>
<img src="../assets/logos/uclouvain-saint-louis-bruxelles.png" alt="UCLouvain Saint-Louis Bruxelles logo" loading="lazy" decoding="async" data-canon-logo="logo:uclouvain-saint-louis-bruxelles"></div>""", False),
    ("Film, improv, languages", "film-improv", f"""
<p class="eyebrow">Education \u00b7 film, improv, languages</p>
<h2 class="station-title">Sound, film, improv</h2>
<ul class="facts">
<li><strong>INSAS, Brussels.</strong> Sound engineering studies: attended, never completed, no degree.</li>
<li><strong>The Groundlings, Los Angeles.</strong> Improv Workshop A (2025).</li>
</ul>
<div class="lang-lines">
<p>French, native</p>
<p>English, fluent</p>
<p class="passive">Mandarin Chinese and Dutch: passive knowledge only</p>
</div>""", False),
]
simple_page("education", "Education", D["seo"]["education"], education_sections,
            "../contact/", "../press/#last")

# ---------- Contact (/contact/) ----------
# v13: Contact = 2 stations. Agent layer stays in the discreet footer.
contact_sections = [
    ("Contact", "contact", f"""
<section class="page-hero hero-grid">
<div>
<p class="eyebrow">Contact \u00b7 New York</p>
<h1>{E(D['contact_page']['title'])}</h1>
<p class="contact-reveal"><button type="button" id="reveal">Show my email address</button>
<span id="addr" aria-live="polite"></span></p>
<noscript><p class="contact-second"><a href="{E(D['contact']['linkedin'])}" target="_blank" rel="me noopener noreferrer">LinkedIn</a></p></noscript>
<p class="contact-second">LinkedIn: <a href="{E(D['contact']['linkedin'])}" target="_blank" rel="me noopener noreferrer">eloigerard</a></p>
<p class="detail">Muse, my personal agent, helps prepare replies; I approve anything sent. Replies are deferred.</p>
</div>
<img src="../eloi.jpg" alt="Portrait of Eloi Gerard" width="160" height="160">
</section>""", False),
    ("Elsewhere", "elsewhere", f"""
<p class="eyebrow">Elsewhere</p>
<h2 class="station-title">Elsewhere</h2>
<div class="media-grid">
{media_card("https://getimmersia.com", "Product", "Immersia", "getimmersia.com", "../assets/canon/immersia-platform-cover-immersia-hero.webp")}
{media_card("https://www.citylayertours.com/", "Field brand", "City Layer Tours", "citylayertours.com", "../assets/canon/city-layer-tours-cover-clt-reel-grand-central-cover.webp")}
{media_card("https://github.com/eloigerard", "Profile", "GitHub", "github.com/eloigerard", "../assets/canon/immersia-platform-screenshot-demo-new-york-hero.webp")}
{media_card("https://www.imdb.com/name/nm3538645/", "Profile", "IMDb", "imdb.com", "../assets/canon/cannibal-cover-cannibal-trailer.webp")}
</div>""", True),
]
if WORLD:
    contact_html = assemble_world("../", "contact",
        page_head(f"{D['name']} — Contact", D["seo"]["contact"], D["url"] + "contact/", "../",
                  [person, breadcrumb([("Home", D["url"]), ("Contact", D["url"] + "contact/")])],
                  "profile", body_class="world", page="contact"), contact_sections,
        prev_url="../education/#last")
else:
    contact_html = page_head(f"{D['name']} — Contact", D["seo"]["contact"],
                             D["url"] + "contact/", "../", person, "profile") \
        + site_header("../", "contact") + "".join(
            f'<section class="block">{html}</section>' for _l, _i, html, _w in contact_sections) \
        + site_footer("../")
(HERE / "contact").mkdir(exist_ok=True)
(HERE / "contact" / "index.html").write_text(contact_html)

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

print("generated: index.html work/ press/ cv/ expertise/ recognition/ education/ contact/ profile/ work/ profile.json llms.txt agent-card.json README-profile.md sitemap.xml robots.txt portfolio.json work.md assets/site.css design-tokens.json")
