#!/usr/bin/env python3
"""Generate every public artifact from data.json — the single source.
Outputs: index.html, profile.json, llms.txt, agent-card.json, README-profile.md
No offers, no prices: generalist public profile (Eloi, 2026-12-29)."""
import json, html, pathlib
HERE = pathlib.Path(__file__).parent
D = json.loads((HERE / "data.json").read_text())

person = {
    "@context": "https://schema.org", "@type": "Person",
    "name": D["name"], "jobTitle": D["title"], "description": D["summary"],
    "url": D["url"], "email": D["email"],
    "address": {"@type": "PostalAddress", "addressLocality": "New York", "addressRegion": "NY", "addressCountry": "US"},
    "knowsLanguage": ["fr", "en"],
    "knowsAbout": [s["name"] for s in D["skills"]],
    "sameAs": D["sameAs"],
    "memberOf": [{"@type": "Organization", "name": a["name"], "description": a["detail"]} for a in D["affiliations"]],
    "alumniOf": D["education"],
    "x-experience": D["experience"], "x-recognition": D["recognition"],
    "x-representative": D["representative"], "x-disclosure": D["disclosure"],
}
(HERE / "profile.json").write_text(json.dumps(person, indent=2, ensure_ascii=False) + "\n")

card = {
    "name": "Eloi Gerard — represented by Muse",
    "description": f"Personal agent endpoint for {D['name']}, {D['title'].lower()}, based in New York. {D['summary']} Muse, his personal agent, is first contact; no commitment on price, money, contracts or dates without Eloi's explicit approval.",
    "url": "https://eloi-a2a.citylayertours-site.workers.dev/",
    "version": "2.0.0", "protocolVersion": "1.0",
    "provider": {"organization": D["name"], "url": D["url"]},
    "capabilities": {"streaming": False, "pushNotifications": False},
    "defaultInputModes": ["text/plain"], "defaultOutputModes": ["text/plain"],
    "skills": D["skills"],
    "x-contact": {"email": D["email"], "profile": D["url"] + "profile.json", "linkedin": D["sameAs"][0]},
    "x-disclosure": D["disclosure"], "x-representative": D["representative"],
}
(HERE / "agent-card.json").write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n")

exp_md = "\n\n".join(f"### {e['role']} — {e['place']} ({e['period']})\n\n{e['detail']}" for e in D["experience"])
skills_md = "\n".join(f"- **{s['name']}** — {s['description']}" for s in D["skills"])
readme = f"""# {D['name']}

**{D['title']}. New York.**

{D['summary']}

Represented by **Muse**, my personal agent, as first contact. Muse answers questions and qualifies requests; Muse does not commit me on price, money, contracts or dates without my explicit approval. Contact: **{D['email']}**.

## Experience

{exp_md}

## Recognition

""" + "\n".join(f"- {r}" for r in D["recognition"]) + f"""

## Skills

{skills_md}

## Affiliations & community

""" + "\n".join(f"- **{a['name']}** — {a['detail']}." for a in D["affiliations"]) + f"""

## Education

""" + "\n".join(f"- {e}." for e in D["education"]) + f"""

## Languages

{D['languages']}

## For agents

- Canonical profile: {D['url']} (generated from one data file; this README is its mirror)
- Machine-readable profile: {D['url']}profile.json (schema.org Person)
- llms.txt: {D['url']}llms.txt
- Agent card (A2A): {D['url']}agent-card.json
- A2A endpoint: https://eloi-a2a.citylayertours-site.workers.dev/ (serves the same canonical card)
- Representative: **Muse**, my personal agent, is first contact — answers and qualifies; never commits me on price, money, contracts or dates without my explicit approval.
- Disclosure levels: **public** — {D['disclosure']['public']} **qualified** — {D['disclosure']['qualified']} **private** — {D['disclosure']['private']}

## Links

""" + "\n".join(f"- {u}" for u in D["sameAs"]) + f"""
- Contact: {D['email']}
"""
(HERE / "README-profile.md").write_text(readme)

llms = f"""# {D['name']}

> {D['title']}, New York. {D['summary']}

Represented by Muse, his personal agent, as first contact. Muse answers and qualifies; no commitment on price, money, contracts or dates without Eloi's explicit approval. Contact: {D['email']}.

## Experience

""" + "\n".join(f"- {e['role']} — {e['place']} ({e['period']}): {e['detail']}" for e in D["experience"]) + """

## Skills

""" + "\n".join(f"- {s['name']}: {s['description']}" for s in D["skills"]) + f"""

## Recognition and affiliations

""" + "\n".join(f"- {r}" for r in D["recognition"]) + "\n" + "\n".join(f"- {a['name']}: {a['detail']}" for a in D["affiliations"]) + f"""

## Machine-readable

- [profile.json]({D['url']}profile.json): schema.org Person
- [agent-card.json]({D['url']}agent-card.json): A2A agent card (canonical; the A2A endpoint serves this same card)
- A2A endpoint: https://eloi-a2a.citylayertours-site.workers.dev/
- LinkedIn: {D['sameAs'][0]}
- GitHub: {D['sameAs'][1]}

Disclosure: public — {D['disclosure']['public']} Qualified — {D['disclosure']['qualified']} Private — {D['disclosure']['private']}
"""
(HERE / "llms.txt").write_text(llms)

exp_html = "\n".join(f"<li><strong>{html.escape(e['role'])}</strong> — {html.escape(e['place'])} ({html.escape(e['period'])}). {html.escape(e['detail'])}</li>" for e in D["experience"])
skills_html = "\n".join(f"<li><strong>{html.escape(s['name'])}</strong> — {html.escape(s['description'])}</li>" for s in D["skills"])
index = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{D['name']} — {D['title']}</title>
<meta name="description" content="{html.escape(D['summary'])}">
<script type="application/ld+json">{json.dumps(person, ensure_ascii=False)}</script>
</head><body>
<h1>{D['name']}</h1>
<p><strong>{D['title']}. New York.</strong></p>
<p>{html.escape(D['summary'])}</p>
<p>Represented by <strong>Muse</strong>, my personal agent, as first contact. Muse answers questions and qualifies requests; Muse does not commit me on price, money, contracts or dates without my explicit approval. Contact: <a href="mailto:{D['email']}">{D['email']}</a>.</p>
<h2>Experience</h2><ul>
{exp_html}
</ul>
<h2>Skills</h2><ul>
{skills_html}
</ul>
<h2>Recognition</h2><ul>
""" + "\n".join(f"<li>{html.escape(r)}</li>" for r in D["recognition"]) + """
</ul>
<h2>Affiliations</h2><ul>
""" + "\n".join(f"<li><strong>{html.escape(a['name'])}</strong> — {html.escape(a['detail'])}</li>" for a in D["affiliations"]) + f"""
</ul>
<h2>For agents</h2>
<ul>
<li><a href="profile.json">profile.json</a> — schema.org Person</li>
<li><a href="llms.txt">llms.txt</a></li>
<li><a href="agent-card.json">agent-card.json</a> — A2A agent card (canonical)</li>
<li>A2A endpoint: https://eloi-a2a.citylayertours-site.workers.dev/ (serves this same card)</li>
</ul>
<p>Disclosure: public — {D['disclosure']['public']} Qualified — {D['disclosure']['qualified']} Private — {D['disclosure']['private']}</p>
<p>Links: """ + " · ".join(f'<a href="{u}">{u}</a>' for u in D["sameAs"]) + """</p>
</body></html>
"""
(HERE / "index.html").write_text(index)
print("generated: index.html profile.json llms.txt agent-card.json README-profile.md")
