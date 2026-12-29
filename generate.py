#!/usr/bin/env python3
"""Generate every public artifact from data.json — the single source.
Outputs: index.html, profile.json, llms.txt, agent-card.json,
README-profile.md, sitemap.xml, robots.txt.
Generalist public profile, no offers, no prices, no plain-text email
(Eloi, 2026-12-29). The contact address is assembled in the browser
only when a human clicks the reveal button; agents use the A2A endpoint."""
import json, html, pathlib
HERE = pathlib.Path(__file__).parent
D = json.loads((HERE / "data.json").read_text())
E = html.escape
IMG = D["url"] + "eloi.jpg"
DESC = (f"{D['name']} — {D['title']}. {D['headline']} "
        "Brussels, Shanghai, Los Angeles, New York.")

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
    "x-experience": D["experience"], "x-highlights": D["highlights"],
    "x-representative": D["representative"], "x-disclosure": D["disclosure"],
    "x-contact": D["contact"],
}
(HERE / "profile.json").write_text(json.dumps(person, indent=2, ensure_ascii=False) + "\n")

card = {
    "name": "Eloi Gerard — represented by Muse",
    "description": (f"Personal agent endpoint for {D['name']}, {D['title'].lower()}, "
                    f"based in New York. {D['summary']} Muse, his personal agent, is "
                    "first contact; no commitment on price, money, contracts or dates "
                    "without Eloi's explicit approval. No email address is published; "
                    "contact Eloi through this A2A endpoint or LinkedIn."),
    "url": D["contact"]["a2a"], "version": "2.1.0", "protocolVersion": "1.0",
    "provider": {"organization": D["name"], "url": D["url"]},
    "capabilities": {"streaming": False, "pushNotifications": False},
    "defaultInputModes": ["text/plain"], "defaultOutputModes": ["text/plain"],
    "skills": D["skills"],
    "x-contact": {"profile": D["url"] + "profile.json",
                  "linkedin": D["contact"]["linkedin"], "note": D["contact"]["note"]},
    "x-disclosure": D["disclosure"], "x-representative": D["representative"],
}
(HERE / "agent-card.json").write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n")

exp_md = "\n\n".join(f"### {e['role']} — {e['place']} ({e['period']})\n\n{e['detail']}" for e in D["experience"])
skills_md = "\n".join(f"- **{s['name']}** — {s['description']}" for s in D["skills"])
readme = f"""# {D['name']}

**{D['title']}. New York.**

{D['summary']}

Represented by **Muse**, my personal agent, as first contact. Muse answers questions and qualifies requests; Muse does not commit me on price, money, contracts or dates without my explicit approval. No email address is published here, to keep scrapers out: contact me through [{D['url']}]({D['url']}), LinkedIn, or the A2A endpoint below.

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
- A2A endpoint: {D['contact']['a2a']} (serves the same canonical card)
- Representative: **Muse**, my personal agent, is first contact — answers and qualifies; never commits me on price, money, contracts or dates without my explicit approval.
- Disclosure levels: **public** — {D['disclosure']['public']} **qualified** — {D['disclosure']['qualified']} **private** — {D['disclosure']['private']}

## Links

""" + "\n".join(f"- [{l['label']}]({l['url']})" for l in D["links"]) + "\n"
(HERE / "README-profile.md").write_text(readme)

llms = f"""# {D['name']}

> {D['title']}, New York. {D['summary']}

Represented by Muse, his personal agent, as first contact. Muse answers and qualifies; no commitment on price, money, contracts or dates without Eloi's explicit approval. No email address is published, to keep scrapers out: agents contact Eloi through the A2A endpoint below, humans through {D['url']} or LinkedIn.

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
- [agent-card.json]({D['url']}agent-card.json): A2A agent card (canonical; the A2A endpoint serves this same card)
- A2A endpoint: {D['contact']['a2a']}
- LinkedIn: {D['sameAs'][0]}
- GitHub: {D['sameAs'][1]}

Disclosure: public — {D['disclosure']['public']} Qualified — {D['disclosure']['qualified']} Private — {D['disclosure']['private']}
"""
(HERE / "llms.txt").write_text(llms)

(HERE / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    f"<url><loc>{D['url']}</loc><changefreq>monthly</changefreq><priority>1.0</priority></url>\n"
    "</urlset>\n")
(HERE / "robots.txt").write_text(
    "User-agent: *\nAllow: /\n\n"
    f"# For AI agents: {D['url']}llms.txt and {D['url']}profile.json\n"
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
ld = json.dumps(person, ensure_ascii=False).replace("</", "<\\/")

index = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(D['name'])} — {E(D['title'])}</title>
<meta name="description" content="{E(DESC)}">
<meta name="keywords" content="{E(', '.join(D['keywords']))}">
<meta name="author" content="{E(D['name'])}">
<link rel="canonical" href="{D['url']}">
<link rel="icon" href="eloi.jpg" type="image/jpeg">
<meta property="og:type" content="profile">
<meta property="og:title" content="{E(D['name'])} — {E(D['title'])}">
<meta property="og:description" content="{E(DESC)}">
<meta property="og:url" content="{D['url']}">
<meta property="og:image" content="{IMG}">
<meta property="profile:first_name" content="Eloi">
<meta property="profile:last_name" content="Gerard">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(D['name'])} — {E(D['title'])}">
<meta name="twitter:description" content="{E(DESC)}">
<meta name="twitter:image" content="{IMG}">
<link rel="alternate" type="application/json" href="profile.json" title="Machine-readable profile (schema.org Person)">
<link rel="alternate" type="text/plain" href="llms.txt" title="llms.txt for AI agents">
<script type="application/ld+json">{ld}</script>
<style>
:root{{--bg:#faf9f7;--fg:#1c1a17;--muted:#5c564d;--line:#e3ded4;--accent:#8a5a1e;--card:#fff}}
@media(prefers-color-scheme:dark){{:root{{--bg:#141311;--fg:#ece7dd;--muted:#a89f91;--line:#2e2b26;--accent:#d9a45b;--card:#1d1b18}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);
font:17px/1.65 Georgia,'Times New Roman',serif;-webkit-font-smoothing:antialiased}}
main{{max-width:760px;margin:0 auto;padding:3.5rem 1.25rem 4rem}}
h1,h2,h3{{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;line-height:1.2}}
h1{{font-size:2.6rem;margin:.2rem 0}}h2{{font-size:1.35rem;margin:3rem 0 1rem;
padding-top:1.5rem;border-top:1px solid var(--line);letter-spacing:.02em}}
h3{{font-size:1.05rem;margin:0 0 .3rem}}a{{color:var(--accent)}}
.hero{{display:flex;gap:1.75rem;align-items:center;flex-wrap:wrap}}
.hero img{{width:160px;height:160px;border-radius:50%;object-fit:cover;border:3px solid var(--line)}}
.role{{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;color:var(--accent);
font-weight:600;margin:.3rem 0}}.place{{color:var(--muted);margin:0}}
.lede{{font-size:1.2rem;margin:2rem 0 0}}
ul.plain{{list-style:none;padding:0}}ul.plain li{{margin:.45rem 0}}
.timeline{{list-style:none;padding:0}}.timeline li{{display:flex;gap:1.5rem;margin:1.6rem 0}}
.when{{flex:0 0 150px;color:var(--muted);font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;
font-size:.9rem}}.when span{{display:block}}
.timeline p,.card p{{margin:.2rem 0}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:1rem}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:1.1rem 1.25rem}}
button{{font:inherit;font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;
background:var(--accent);color:#fff;border:0;border-radius:999px;padding:.6rem 1.3rem;cursor:pointer}}
@media(prefers-color-scheme:dark){{button{{color:#141311}}}}
button:focus-visible,a:focus-visible{{outline:3px solid var(--accent);outline-offset:2px}}
footer{{margin-top:3.5rem;padding-top:1.5rem;border-top:1px solid var(--line);color:var(--muted);font-size:.95rem}}
.muted{{color:var(--muted)}}code{{font-size:.92em}}
@media(max-width:560px){{.timeline li{{flex-direction:column;gap:.3rem}}.when{{flex:none}}h1{{font-size:2.1rem}}}}
</style>
</head>
<body>
<main>
<header class="hero">
<img src="eloi.jpg" alt="Portrait of Eloi Gerard" width="160" height="160">
<div>
<h1>{E(D['name'])}</h1>
<p class="role">{E(D['title'])}</p>
<p class="place">New York · Brussels → Shanghai → Los Angeles → New York</p>
</div>
</header>
<p class="lede">{E(D['headline'])}</p>
{about_html}

<section aria-labelledby="contact">
<h2 id="contact">Contact</h2>
<p>No email address is published on this page in plain text — that is how
scrapers harvest addresses for spam. If you are human, reveal it here; it is
assembled in your browser only when you click.</p>
<p><button type="button" id="reveal">Show my email address</button>
<span id="addr" aria-live="polite"></span></p>
<noscript><p>JavaScript is off: reach me through
<a href="{E(D['contact']['linkedin'])}" rel="me noopener">LinkedIn</a>.</p></noscript>
<p class="muted">Agents: use the A2A endpoint below. Muse, my personal agent,
is first contact and qualifies requests.</p>
</section>

<section aria-labelledby="highlights">
<h2 id="highlights">Highlights</h2>
<ul class="plain">
""" + "\n".join(f"<li>{E(h)}</li>" for h in D["highlights"]) + f"""
</ul>
</section>

<section aria-labelledby="experience">
<h2 id="experience">Experience</h2>
<ol class="timeline">
{exp_html}
</ol>
</section>

<section aria-labelledby="expertise">
<h2 id="expertise">Areas of expertise</h2>
<div class="grid">
{skills_html}
</div>
</section>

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

<section aria-labelledby="education">
<h2 id="education">Education</h2>
<ul class="plain">
""" + "\n".join(f"<li><strong>{E(e['name'])}</strong> — {E(e['detail'])}</li>" for e in D["education"]) + f"""
</ul>
<p><strong>Languages.</strong> {E(D['languages'])}</p>
</section>

<section aria-labelledby="links">
<h2 id="links">Elsewhere</h2>
<ul class="plain">
{links_html}
</ul>
</section>

<section aria-labelledby="agents">
<h2 id="agents">For agents</h2>
<p>This page is generated from a single data file, together with its
machine-readable twins. Same facts everywhere, no hand-copied versions.</p>
<ul class="plain">
<li><a href="profile.json"><code>profile.json</code></a> — schema.org Person, structured profile</li>
<li><a href="llms.txt"><code>llms.txt</code></a> — plain-text summary for language models</li>
<li><a href="agent-card.json"><code>agent-card.json</code></a> — A2A agent card (canonical)</li>
<li>A2A endpoint: <a href="{D['contact']['a2a']}"><code>{D['contact']['a2a']}</code></a> — serves the same canonical card</li>
</ul>
<p><strong>Representative.</strong> {E(D['representative']['role'])}</p>
<p><strong>Disclosure levels.</strong> Public — {E(D['disclosure']['public'])}
Qualified — {E(D['disclosure']['qualified'])}
Private — {E(D['disclosure']['private'])}</p>
</section>

<footer>
<p>{E(D['name'])} · New York · Canonical profile:
<a href="{D['url']}">{D['url']}</a></p>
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
}});
</script>
</body>
</html>
"""
(HERE / "index.html").write_text(index)
print("generated: index.html profile.json llms.txt agent-card.json README-profile.md sitemap.xml robots.txt")
