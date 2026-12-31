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
           "profile.json", "portfolio.json", "llms.txt", "agent-card.json",
           "mcp/canon.json", "work.md", "assets/site.css"]
banned = ["Ambient", "AudioContext", "reviewed in batches", "Work with me",
          "Creator/designer — XR", "spatial_audio"]
for rel in outputs:
    text = (HERE / rel).read_text()
    for b in banned:
        check(b not in text, f"{rel} contains banned {b!r}")
home = (HERE / "index.html").read_text()
check("Flagship case study" in home, "home missing flagship label")
check("Get in touch." in home, "home contact heading drift")
work = (HERE / "work/index.html").read_text()
check(work.count("Supporting work") >= 4, "work page supporting hierarchy missing")
# No hex colour literals in generate.py component CSS outside token rendering
gen = (HERE / "generate.py").read_text()
hexes = re.findall(r"#[0-9a-fA-F]{6}\b", gen)
check(not hexes, f"hex literals in generate.py: {hexes}")
for rel in ["profile.json", "portfolio.json", "agent-card.json", "mcp/canon.json"]:
    json.loads((HERE / rel).read_text())

# --- D9 visual identity: dark, sans only, gold accent, fixed place, plain CV ---
design = D["design"]
for scheme in ("dark", "light"):
    c = design["color"][scheme]
    check(c["bg"] == "#000000", f"D9 {scheme} bg not black: {c['bg']}")
    check(c["accent"] == "#d8b25c", f"D9 {scheme} accent not gold: {c['accent']}")
    check(c["text"] == "#f2efe9", f"D9 {scheme} text drift: {c['text']}")
check(set(design["font"]) == {"sans"}, f"D9 font keys drift: {list(design['font'])}")
check("Archivo" in design["font"]["sans"], "D9 sans is not Archivo")
css = (HERE / "assets/site.css").read_text()
for banned_font in ("Fraunces", "Newsreader", "Schibsted", "Georgia", "font-serif", ", serif"):
    check(banned_font not in css, f"D9 banned font in site.css: {banned_font}")
    check(banned_font not in home, f"D9 banned font in home: {banned_font}")
check("color-scheme:dark" in css, "D9 color-scheme not dark-only")
check("night-street.jpg" in css and "position:fixed" in css,
      "D9 fixed place background missing")
check((HERE / "assets/night-street.jpg").exists(), "D9 background photo missing")
check("grayscale(1)" in css and "grayscale(0)" in css,
      "D9 portrait black-and-white to colour reveal missing")
cv_html = (HERE / "cv/index.html").read_text()
check('class="page-cv"' in cv_html, "D9 CV plain-background class missing")
check("Archivo" in home, "D9 Archivo not loaded on home")

if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK: D1-D9 conformance on", len(outputs), "outputs")
