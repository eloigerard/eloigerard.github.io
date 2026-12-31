#!/usr/bin/env python3
"""Brand-guideline validator for the personal site (D1-D8, 2026-12-31).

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
           "contact/index.html", "profile.json", "portfolio.json", "llms.txt", "agent-card.json",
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
check(home.count('class="station"') >= 7, "home stations shrank")
for rel in ["index.html", "work/index.html", "cv/index.html", "contact/index.html"]:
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
if errors:
    print("VALIDATOR FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)
print("validator OK: D1-D8 conformance on", len(outputs), "outputs")
