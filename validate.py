#!/usr/bin/env python3
"""Brand-guideline validator for the personal site (D1-D9, 2026-12-31).

Fails if public outputs drift from the decided guidelines: title, no
offers/pricing/batch-review wording, no ambient audio, flagship hierarchy,
agent layer in background. Run after generate.py, before publishing.
"""
import json, pathlib, re, sys
HERE = pathlib.Path(__file__).parent
errors = []
def check(cond, msg):
    if not cond: errors.append(msg)

D = json.loads((HERE / "data.json").read_text())
check(D["title"] == "Creative Technologist — XR, smart glasses & AI agents",
      f"title drift: {D['title']!r}")
check("spatial_audio" not in D.get("motion", {}), "spatial_audio back in motion flags")
tiers = [p.get("tier") for p in D["portfolio"]["projects"]]
check(tiers == ["flagship"] + ["supporting"] * 4, f"portfolio tiers drift: {tiers}")

outputs = ["index.html", "work/index.html", "work/immersia/index.html", "cv/index.html",
           "press/index.html", "expertise/index.html", "recognition/index.html",
           "education/index.html", "contact/index.html", "profile.json", "portfolio.json", "llms.txt", "agent-card.json",
           "mcp/canon.json", "work.md", "assets/site.css"]
banned = ["Ambient", "AudioContext", "reviewed in batches", "Work with me",
          "Creator/designer — XR", "spatial_audio"]
for rel in outputs:
    text = (HERE / rel).read_text()
    for b in banned:
        check(b not in text, f"{rel} contains banned {b!r}")
home = (HERE / "index.html").read_text()
check("Flagship case study" in home, "home missing flagship label")
contact = (HERE / "contact/index.html").read_text()
check("Get in touch." in contact, "contact heading drift")
check('aria-current="page">Contact' in contact, "contact not in main menu")
check(home.count('class="station"') == 6, "v13: home must have 6 stations")
for rel in ["index.html", "work/index.html", "press/index.html", "cv/index.html",
            "expertise/index.html", "recognition/index.html", "education/index.html",
            "contact/index.html"]:
    t = (HERE / rel).read_text()
    check(t.count("<h1") == 1, f"{rel} must have exactly one h1")
    check('rel="canonical"' in t and 'property="og:title"' in t, f"{rel} missing SEO head")
work = (HERE / "work/index.html").read_text()
check(work.count("Supporting work") >= 4, "work page supporting hierarchy missing")
# No hex colour literals in generate.py component CSS outside token rendering
gen = (HERE / "generate.py").read_text()
hexes = re.findall(r"#[0-9a-fA-F]{6}\b", gen)
check(not hexes, f"hex literals in generate.py: {hexes}")
for rel in ["profile.json", "portfolio.json", "agent-card.json", "mcp/canon.json"]:
    json.loads((HERE / rel).read_text())
# D9 "L'ange / le guide": dark everywhere, single gold accent, Archivo only,
# place filtered deep black-and-white, portrait B&W -> colour, CV solid.
pal = D["design"]["color"]["dark"]
check(pal == {"accent": "#a98a3f", "bg": "#000000", "bg-soft": "#0a0a0a",
              "line": "#3a382f", "muted": "#9a958a", "on-accent": "#000000",
              "panel": "#0a0a0a", "surface": "#0a0a0a", "text": "#f2efe9"},
      f"D9 palette drift: {pal}")
check(D["design"]["color"]["light"] == pal, "D9: light scheme must equal dark (dark everywhere)")
check(all("Archivo" in f for f in D["design"]["font"].values()), "D9: Archivo only")
check(D["splat"]["grade"].get("grayscale") == 1, "D9: splat grade must be grayscale")
check(D["background"]["mode"] in ("sprite","photo") and not D["splat"]["enabled"], "background mode, splat off")
css = (HERE / "assets/site.css").read_text()
check("color-scheme:dark" in css and "color-scheme:light" not in css, "D9: color-scheme dark only")
check("grayscale(1)" in css, "D9: B&W grade / portrait missing in CSS")
check(".hero-grid img:hover" in css and "grayscale(0)" in css, "D9: portrait colour on hover missing")
cv = (HERE / "cv/index.html").read_text()
check("world world-solid" not in cv, "v10: CV must have a place background, not solid")
for rel in outputs + ["generate.py", "data.json"]:
    text = (HERE / rel).read_text()
    for old in ["Fraunces", "Newsreader", "Schibsted"]:
        check(old not in text, f"D9: {rel} still references {old}")

# v4 (Eloi 2026-12-31): left menu is the ONLY navigation; cards never scroll.
# No internal page/station links inside panels (external + machine-readable
# files allowed), and no scrollable panel CSS.
check("overflow-y:auto" not in css.split(".station-nav")[0].split(".panel{")[-1],
      "v4: panel must not scroll (overflow-y:auto on .panel)")
check("overflow:visible" in css and "max-width:clamp(44rem,64vw,58rem)" in css,
      "v9: fluid wider panel, overflow:visible missing")
_machine = (".txt", ".json", ".xml", ".md")
for rel in ["index.html", "work/index.html", "work/immersia/index.html", "press/index.html",
            "cv/index.html", "expertise/index.html", "recognition/index.html",
            "education/index.html", "contact/index.html"]:
    t = (HERE / rel).read_text()
    for panel in re.findall(r'<div class="panel[^"]*">(.*?)</div></section>', t, re.S):
        for href in re.findall(r'<a [^>]*href="([^"]+)"', panel):
            if href.startswith(("http://", "https://")) and "eloigerard.github.io" not in href:
                continue  # external content link
            if any(href.split("#")[0].endswith(m) for m in _machine):
                continue  # machine-readable file (footer / agents)
            check(False, f"v4: internal link inside card on {rel}: {href}")

if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK: D1-D9 conformance on", len(outputs), "outputs")

# v5: 3-level menu, CV positions by city period (no Hong Kong, no Elsewhere),
# Expertise/Recognition/Education/Press as main-menu pages, print CV complete.
check("Elsewhere" not in cv, "v5: CV Elsewhere must be gone")
check("data-group=\"Hong Kong\"" not in cv, "v13: Hong Kong must not be a CV period")
check("Made in My Street" in cv, "v13: Made in My Street sits inside the Asia period")
check("print-only" in cv and "Television Academy" in cv, "v5: print CV must stay complete")
for rel, label in [("press/index.html","Press"),("expertise/index.html","Expertise"),
                   ("recognition/index.html","Recognition"),("education/index.html","Education")]:
    t = (HERE / rel).read_text()
    check(f'aria-current="page">{label}' in t, f"v5: {label} not current in main menu")
    check(t.count('class="station"') >= 3, f"v5: {label} stations too few")
check('data-group="Immersia"' in work and "nav-subsub" in work, "v5: Work 3-level menu missing")
check(len(D.get("press", [])) >= 5, "v5: press items missing in data.json")
check(all(p["url"].startswith("http") for p in D.get("press", [])), "v5: press urls must be real external")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK v5 additions")

# v11 (Eloi 2026-12-31): ONE street for the whole site, independent of the
# menu. Every forward navigation advances one step through the frame series,
# backward walks it back, end of series loops. No per-menu photo backgrounds.
check(D["background"]["mode"] == "sprite", "v11: sprite street mode")
_st = D["background"].get("street", {})
check(_st.get("frames") == 60 and 1 <= _st.get("frames_per_step", 0) <= 12,
      "v11: street frames/step config missing")
check("places" not in D["background"] and "future_video" not in D["background"],
      "v11: per-menu places / future_video config must be cleaned")
for rel in ["index.html", "work/index.html", "work/immersia/index.html",
            "press/index.html", "expertise/index.html", "recognition/index.html",
            "education/index.html", "contact/index.html", "cv/index.html"]:
    t = (HERE / rel).read_text()
    check("ny-night-sprite.webp" in t and "ny-night-poster.jpg" in t
          and "<canvas></canvas>" in t, f"v11: {rel} missing street sprite/poster/canvas")
    check("AI-generated night walk" in t, f"v11: {rel} missing single street credit")
    # v12 supersedes: place-photo credits now live in illustration
    # figcaptions (canon images per station); the street credit stays single.
    check(t.count("AI-generated night walk") == 1,
          f"v11/v12: {rel} street credit must appear exactly once")
    for _m in ("streetPos", "stepStreet", "streetAnim", "wrapFrame"):
        check(_m in t, f"v11: {rel} missing step-counter marker {_m}")
check((HERE / "assets/ny-night-sprite.webp").exists(), "v11: sprite asset missing")
check("Scroll to move through the place" not in home, "v9: hint must be gone")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK v11 street additions")

# --- v8: main D9 validator controls integrated (cc2de08) ---
check(set(D["design"]["font"]) == {"sans"}, f"D9 font keys drift: {list(D['design']['font'])}")
for _bf in ("Fraunces", "Newsreader", "Schibsted", "Georgia", "font-serif", ", serif"):
    check(_bf not in css, f"D9 banned font in site.css: {_bf}")
    check(_bf not in home, f"D9 banned font in home: {_bf}")
check((HERE / "assets/night-street.jpg").exists(), "D9 background photo missing")
check(D["design"]["radius"]["panel"] == "2px" and D["design"]["shadow"]["md"] == "none",
      "D9 latest design tokens (sharp corners, no shadow) drift")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK v8 additions")

check("#d8b25c" not in css and "#d8b25c" not in home, "D9 revised gold: old #d8b25c forbidden")
check("#8f722f" in css, "D9 revised gold: print gold #8f722f missing")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK v8 gold revision")

# v9 (Eloi 2026-12-31): no hint; every external link opens a new window;
# menu in exact D9 language (no filled gold pill); colours from tokens only;
# canon media formatted by default.
_pages = ["index.html", "work/index.html", "work/immersia/index.html", "press/index.html",
          "cv/index.html", "expertise/index.html", "recognition/index.html",
          "education/index.html", "contact/index.html"]
for rel in _pages:
    t = (HERE / rel).read_text()
    check("world-hint" not in t and "drag to look around" not in t,
          f"v9: hint still present on {rel}")
    for tag in re.findall(r"<a [^>]*>", t):
        href = re.search(r'href="([^"]+)"', tag)
        if not href: continue
        h = href.group(1)
        external = h.startswith(("http://", "https://")) and "eloigerard.github.io" not in h
        machine = any(h.split("#")[0].endswith(m) for m in _machine)
        if external or machine:
            check('target="_blank"' in tag and "noopener" in tag,
                  f"v9: external link without new window on {rel}: {tag[:120]}")
check("background:var(--color-accent);border-color:var(--color-accent)}" not in css,
      "v9: filled gold pill still in CSS")
check('.station-nav a[aria-current="page"]::before' in css,
      "v9: menu active fine-rule missing")
_token_hexes = set(v.lower() for v in pal.values()) | {"#8f722f", "#fff", "#000"}
_css_hexes = {h.lower() for h in re.findall(r"#[0-9a-fA-F]{3,8}\b", css)}
check(_css_hexes <= _token_hexes,
      f"v9: non-token colours in site.css: {_css_hexes - _token_hexes}")
check(css.count("media-card") >= 5, "v9: canon media card system missing")
for rel in ["press/index.html", "contact/index.html"]:  # v13: home/work use index lists, not media cards
    t = (HERE / rel).read_text()
    check(t.count("media-card") >= 3, f"v9: too few canon media cards on {rel}")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK v9 additions")

# v10 (Eloi 2026-12-31): CV has a background too (existing photo reused,
# discreet presence, print stays white); station change = advance through
# the place (Street View / AR glasses), anchors per station, no descent.
check(0 < D["background"]["street"].get("page_presence", {}).get("cv", 1) < 0.8,
      "v11: CV street presence must stay discreet")
check("AI-generated" in cv, "v11: CV street credit missing")
check("print-only" in cv and ".world-bg,.world-veil" in css,
      "v10: print CV must stay complete on white, background hidden")
_tr = D["background"].get("transition", {})
check(_tr.get("mode") == "advance" and 500 <= _tr.get("duration_ms", 0) <= 750,
      "v10: advance transition config missing/out of range")
check(len(_tr.get("anchors", [])) >= 4, "v10: station anchors missing")
for _m in ("world-stage", "is-entering", "is-leaving"):
    check(_m in css and _m in home, f"v10: advance stage marker {_m} missing")
check("plunge" in home and "anchor" in home, "v10: plunge/anchor JS missing")
check("scrollTo(0, startY" not in home, "v10: vertical-descent paging must be gone")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK v10 additions")

# v10 lists (Eloi): no bullet dashes, no separator rules between list items.
check('content:"—"' not in css, "v10: bullet dash still in CSS")
for _sel in (".facts li", ".skill-list li", ".journey li", ".plain-index li", ".index li"):
    for _rule in re.findall(re.escape(_sel) + r"\{[^}]*\}", css):
        check(not re.search(r"border-(top|bottom):(?!0[;}])", _rule),
              f"v10: separator rule between list items: {_rule[:90]}")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK v10 list additions")

# v11 type (Eloi 2026-12-31): modular scale ratio ~1.25 on 17px base,
# editorial titles, no display enormity (name on home excepted, capped).
_txt = D["design"]["text"]
check(_txt["base"] == "17px" and _txt["display"] == "clamp(2.5rem,5vw,3.25rem)",
      f"v11 type: base/display drift {_txt}")
check(_txt["h2-lg"] == "clamp(1.75rem,3vw,2.125rem)" and _txt["lede"].endswith("1.3125rem)"),
      "v11 type: station title / lede drift")
check(D["design"]["leading"] == {"body": "1.55", "display": "1.08", "heading": "1.12"},
      "v11 type: leading drift")
check("clamp(2.5rem,4.8vw,3.7rem)" not in css and "6.8rem" not in css,
      "v11 type: old oversized display still in CSS")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK v11 type additions")

# v12 (Eloi 2026-12-31): canon illustrations per station, config-driven.
_ill = D.get("illustrations", {}).get("stations", {})
check(len(_ill) >= 38, f"v12: illustrations shrank to {len(_ill)}")
for _k, _v in _ill.items():
    check(bool(_v.get("media_refs") or _v.get("image")) and bool(_v.get("relevance")),
          f"v12/v15: {_k} missing media_refs/image/relevance")
    if _v.get("image") and not _v["image"].startswith("http"):
        check((HERE / _v["image"]).exists(), f"v12: {_k} image missing on disk {_v['image']}")
check(".illustration" in css and "grayscale(1)" in css, "v12: illustration D9 grade missing")
_all = "".join((HERE / r).read_text() for r in
               ["index.html","work/index.html","work/immersia/index.html","press/index.html","cv/index.html",
                "expertise/index.html","recognition/index.html","education/index.html","contact/index.html"])
check(_all.count('class="illustration') >= 38, "v12: illustrations not rendered")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK v12 illustrations")

# v13 (Eloi 2026-12-31): validated structure, 8 menu entries, 44 stations.
check([n["label"] for n in D["site"]["nav"]] ==
      ["Home", "Work", "Expertise", "CV", "Recognition", "Press", "Education", "Contact"],
      "v13: menu order drift")
_counts = {"index.html": 6, "work/index.html": 14, "expertise/index.html": 5,
           "cv/index.html": 4, "recognition/index.html": 5, "press/index.html": 5,
           "education/index.html": 3, "contact/index.html": 2}
for _rel, _n in _counts.items():
    check((HERE / _rel).read_text().count('class="station"') == _n,
          f"v13: {_rel} must have {_n} stations")
check(sum(_counts.values()) == 44, "v13: total stations must be 44")
check(len(D["skills"]) == 5 and all(s.get("proof") and s.get("tools") for s in D["skills"]),
      "v13: expertise must be 5 areas with proof and tools")
check(len(D.get("archive", [])) == 4, "v13: work archive must have 4 eras")
check(len(D["archive"][0]["items"]) == 16, "v13: Shanghai archive must list 16 cases")
check(len(D.get("testimonials", [])) == 3, "v13: only the 3 ready testimonials")
check(all(p.get("canon_id") for p in D.get("press", [])), "v13: press must trace to canon ids")
_all13 = "".join((HERE / r).read_text() for r in _pages)
for _b in ["Puppedy", "US Ghost Adventures", "Reuters", "San Francisco Tribune",
           "1,023", "demo project", "Work with me", "Book a call", "$/hour", "per hour"]:
    check(_b not in _all13, f"v13: banned content on site: {_b}")
check("4.8/5 from 107 reviews as of 3 December 2026" in _all13,
      "v13: dated CLT field proof missing")
check("attended, never completed, no degree" in _all13, "v13: INSAS wording drift")
check("passive knowledge only" in _all13, "v13: languages wording drift")
check("My role: Executive producer" in work, "v13: exact supporting roles missing")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK v13 structure")

# v14 (Eloi 2026-12-31): canon wiring. Facts come from the private canon
# through the committed filtered snapshot canon/site.json; data.json keeps
# design, stations, editorial copy, illustrations, SEO and display wording.
_snap_path = HERE / "canon" / "site.json"
check(_snap_path.exists(), "v14: canon/site.json snapshot missing")
check((HERE / "refresh_canon.py").exists(), "v14: refresh_canon.py missing")
_snap = json.loads(_snap_path.read_text())
_prov = _snap.get("provenance", {})
check(_prov.get("source_repo") == "eloigerard/perso"
      and _prov.get("source_path") == "career/build/site.json",
      f"v14: snapshot provenance source drift: {_prov}")
check(bool(re.fullmatch(r"[0-9a-f]{7,40}", _prov.get("source_commit", ""))),
      "v14: snapshot provenance commit missing/invalid")
check(bool(re.fullmatch(r"[0-9a-f]{64}", _prov.get("source_sha256", ""))),
      "v14: snapshot provenance sha256 missing/invalid")
check(bool(_prov.get("imported_at")) and bool(_prov.get("source_generated")),
      "v14: snapshot provenance dates missing")
check(_prov.get("counts") == {k: len(v) for k, v in _snap.items() if k != "provenance"},
      "v14: snapshot provenance counts incoherent")
_canon = {}
for _section in ("works", "events", "people", "media", "press", "testimonials",
                 "positions", "skills", "education", "awards"):
    for _entity in _snap[_section]:
        _canon[_entity["id"]] = _entity
for _key, _logo in _snap["logos"].items():
    _canon["logo:" + _key] = _logo
def _refs(o, acc):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("canon_ref", "logo_ref", "media_ref") and isinstance(v, str):
                acc.add(v)
            elif k in ("canon_refs", "logo_refs", "media_refs") and isinstance(v, list):
                acc.update(x for x in v if isinstance(x, str))
            else:
                _refs(v, acc)
    elif isinstance(o, list):
        for x in o:
            _refs(x, acc)
    return acc
_unresolved = sorted(r for r in _refs(D, set()) if r not in _canon)
check(not _unresolved, f"v14: unresolved canon_refs: {_unresolved}")
_featured = {w["id"] for w in _snap["works"] if w.get("featured")}
check(_featured == {"work:immersia-platform", "work:anna", "work:thomas-cook-bhutan",
                     "work:drift-king-legend", "work:under-the-skin"},
      f"v14: featured works must be the D3 five: {_featured}")
check([p["canon_ref"] for p in D["portfolio"]["projects"]] ==
      ["work:immersia-platform", "work:anna", "work:thomas-cook-bhutan",
       "work:drift-king-legend", "work:under-the-skin"],
      "v14: portfolio order must be flagship + 4 supporting (D3)")
check({t["id"] for t in _snap["testimonials"]} ==
      {t["canon_ref"] for t in D["testimonials"]} and len(_snap["testimonials"]) == 3,
      "v14: only the 3 ready testimonials, all referenced")
check(all(m.get("publish") in ("ready", "candidate") and m.get("rights") == "own"
          for m in _snap["media"]),
      "v15: snapshot media must be own ready/candidate (Eloi 2026-12-31)")
check(all(m.get("file") and (HERE / m["file"]).exists() and m.get("alt")
          for m in _snap["media"]),
      "v15: every snapshot media needs a local optimised file and alt text")
check(all(l.get("file") and (HERE / l["file"]).exists()
          for l in _snap["logos"].values()),
      "v15: every snapshot logo needs a local file (no hotlink)")
check(all("pricing" not in (m.get("id", "") + m.get("role", "")) for m in _snap["media"]),
      "v14: pricing media metadata must not enter the public snapshot")
check(all("path" not in m for m in _snap["media"]),
      "v14: internal media paths must not enter the public snapshot")
# Press: own case studies, store listings and the LinkedIn profile stay out
# of the Press page; entries the canon export does not carry yet are pinned.
_pending = sorted(p["canon_id"] for p in D["press"] if p.get("canon_pending_export"))
check(_pending == sorted(D["canon"]["pending_press_ids"]),
      f"v14: pending press set drifted: {_pending}")
_press_html = (HERE / "press/index.html").read_text()
for _p in _snap["press"]:
    if _p.get("type") in ("feature", "sales_listing") \
            or "getimmersia.com/case-studies" in _p["url"]:
        check(_p["url"] not in _press_html,
              f"v14: own/store/profile press leaked into Press page: {_p['id']}")
check(all(p["canon_id"] != "press:eloi-gerard-linkedin" for p in D["press"]),
      "v14: LinkedIn profile must stay out of Press items")
for _p in D["press"]:
    if not _p.get("canon_pending_export"):
        check(_canon.get(_p["canon_id"], {}).get("url") == _p["url"],
              f"v14: resolved press drifted from canon: {_p['canon_id']}")
# Forbidden / private content: zero in the snapshot and in generated HTML.
_snap_text = _snap_path.read_text()
_html_all = "".join((HERE / r).read_text() for r in _pages)
for _bad in ["Puppedy", "ECRU", "AIIB", "46,xx", "US Ghost", "docs.google.com", "Work with me",
             "Book a call", "$/hour", "per hour", "1,023", "demo project"]:
    check(_bad not in _snap_text, f"v14: forbidden {_bad!r} in canon snapshot")
    check(_bad not in _html_all, f"v14: forbidden {_bad!r} in generated HTML")
check(not re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", _html_all),
      "v14: plain-text email in generated HTML")
check(not re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", _snap_text),
      "v14: plain-text email in canon snapshot")
# Exact roles and dated field proof, resolved from the canon.
_roles = {w["id"]: w["role"] for w in _snap["works"]}
check(_roles["work:anna"] == "Co-founder / product lead", "v14: Anna role drift")
for _wid in ("work:thomas-cook-bhutan", "work:drift-king-legend"):
    check(_roles[_wid] == "Executive producer", f"v14: exact role drift {_wid}")
check("4.8/5 from 107 reviews as of 3 December 2026" in _html_all,
      "v14: dated CLT proof missing")
check("canon_source" not in D and D.get("canon", {}).get("snapshot") == "canon/site.json",
      "v14: data.json canon wiring block drift")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK v14 canon wiring")

# v14 SEO + GA4 (Eloi 2026-12-31): clean before production.
_seo_pages = {"index.html": "", "work/index.html": "work/",
              "work/immersia/index.html": "work/immersia/",
              "expertise/index.html": "expertise/", "cv/index.html": "cv/",
              "recognition/index.html": "recognition/", "press/index.html": "press/",
              "education/index.html": "education/", "contact/index.html": "contact/"}
_titles, _descs = set(), set()
for _rel, _path in _seo_pages.items():
    _t = (HERE / _rel).read_text()
    _title = re.search(r"<title>(.*?)</title>", _t, re.S)
    _desc = re.search(r'<meta name="description" content="(.*?)"', _t)
    check(bool(_title and _title.group(1).strip()), f"SEO: {_rel} missing title")
    check(bool(_desc and 50 <= len(_desc.group(1)) <= 220),
          f"SEO: {_rel} meta description missing or out of range")
    if _title: _titles.add(_title.group(1))
    if _desc: _descs.add(_desc.group(1))
    check(f'<link rel="canonical" href="https://eloigerard.github.io/{_path}">' in _t,
          f"SEO: {_rel} canonical drift")
    for _prop in ("og:title", "og:description", "og:url", "og:image"):
        check(f'property="{_prop}"' in _t, f"SEO: {_rel} missing {_prop}")
    check('name="twitter:card"' in _t, f"SEO: {_rel} missing twitter card")
    check("https://eloigerard.github.io/eloi.jpg" in _t, f"SEO: {_rel} OG image drift")
    _h1 = [m.start() for m in re.finditer(r"<h1\b", _t)]
    _h2 = [m.start() for m in re.finditer(r"<h2\b", _t)]
    check(len(_h1) == 1 and (not _h2 or _h1[0] < _h2[0]),
          f"SEO: {_rel} must have one H1 before any H2")
    for _img in re.findall(r"<img [^>]*>", _t):
        check("alt=" in _img, f"SEO: {_rel} image without alt: {_img[:80]}")
    # Dedicated GA4 only, exactly one config per page, no product ids, no GTM.
    check(_t.count("gtag/js?id=G-6PGHF6NS15") == 1
          and _t.count("gtag('config','G-6PGHF6NS15')") == 1,
          f"GA4: {_rel} dedicated tag missing or duplicated")
    for _bad_id in ("GTM-KVK3MP8W", "G-SLJ084JS9Q", "G-YMZMCM6LL9", "fbevents"):
        check(_bad_id not in _t, f"GA4: {_rel} still carries product tag {_bad_id}")
check(len(_titles) == len(_seo_pages), "SEO: page titles must be unique")
check(len(_descs) == len(_seo_pages), "SEO: meta descriptions must be unique")
_sitemap = (HERE / "sitemap.xml").read_text()
check(sorted(re.findall(r"<loc>(.*?)</loc>", _sitemap)) ==
      sorted("https://eloigerard.github.io/" + p for p in _seo_pages.values()),
      "SEO: sitemap must list exactly the public pages")
_robots = (HERE / "robots.txt").read_text()
check("Allow: /" in _robots and "Sitemap: https://eloigerard.github.io/sitemap.xml" in _robots,
      "SEO: robots.txt drift")
check((HERE / "404.html").exists() and "noindex" in (HERE / "404.html").read_text(),
      "SEO: 404.html missing or indexable")
_profile_alias = (HERE / "profile/index.html").read_text()
check('rel="canonical" href="https://eloigerard.github.io/cv/"' in _profile_alias,
      "SEO: /profile/ must canonicalise to /cv/")
for _rel in ("profile.json", "mcp/canon.json", "agent-card.json"):
    _doc = (HERE / _rel).read_text()
    check("makesOffer" not in _doc, f"SEO: {_rel} must carry no offer (D4)")
    check("Creative Technologist" in _doc and "smart glasses" in _doc,
          f"SEO: {_rel} title D2 drift")
_llms = (HERE / "llms.txt").read_text()
check("Creative Technologist" in _llms and "Television Academy" in _llms
      and "XR-Story" in _llms, "SEO: llms.txt coherence drift")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK v14 SEO + GA4")


# v15 (Eloi 2026-12-31): .well-known A2A discovery + canon media/logos.
_wk = HERE / ".well-known" / "agent-card.json"
check(_wk.exists(), "v15: .well-known/agent-card.json missing")
if _wk.exists():
    check(_wk.read_text() == (HERE / "agent-card.json").read_text(),
          "v15: .well-known card must be identical to agent-card.json")
    _card = json.loads(_wk.read_text())
    check(_card.get("version") == "2.5.0" and "not store, forward or read" in
          _card.get("description", ""), "v15: agent card version/mute wording drift")
check(".well-known/agent-card.json" in _llms, "v15: llms.txt must announce .well-known")
check((HERE / ".nojekyll").exists(), "v15: .nojekyll missing (Pages must serve .well-known)")
_media_shown = re.findall(r'data-canon-media="([^"]+)"', _html_all)
_logos_shown = re.findall(r'data-canon-logo="([^"]+)"', _html_all)
check(len(_media_shown) >= 60, f"v15: too few canon media shown: {len(_media_shown)}")
check(len(set(_media_shown)) >= 45, f"v15: canon media not diverse: {len(set(_media_shown))}")
check(len(_logos_shown) >= 25, f"v15: too few logos shown: {len(_logos_shown)}")
check(all(r in _canon for r in _media_shown + _logos_shown),
      "v15: shown media/logo not traced to canon snapshot")
for _generic in ("assets/work-shanghai.webp", "assets/education-shanghai.webp",
                 "assets/recognition-brussels.webp", "assets/press-brussels.webp"):
    check(_html_all.count(_generic) == 0,
          f"v15: generic place strip still shown: {_generic}")
check("i.ytimg.com" not in _html_all, "v15: YouTube thumbnail hotlink still shown")
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print(f"validator OK v15 media/logos: {len(_media_shown)} canon media, "
      f"{len(_logos_shown)} logos shown")
