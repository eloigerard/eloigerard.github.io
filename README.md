# eloigerard.github.io — canonical public profile

One data file, generated artifacts. Edit `data.json`, run `python3 generate.py`,
commit the regenerated files (including `sitemap.xml` and `robots.txt`).
Do not hand-edit generated artifacts or the profile README mirror.
No email address is published in plain text: humans reveal it on the page
(assembled in the browser on click); agents use the MCP endpoint
(https://eloi-mcp.citylayertours-site.workers.dev/, read-only) for structured
public information. The A2A endpoint is discovery only: messages sent
there are not stored, forwarded or read (decided 2026-12-30).

Generalist public profile: identity, career, skills, recognition, contact,
Muse as representative with limits, disclosure levels. No commercial offers
are published here; offers are decided with Eloi, not by agents.

Selected work lives at `/work/` (Immersia case study at `/work/immersia/`),
generated from the `portfolio` section of `data.json`, with machine-readable
twins `portfolio.json` and `work.md`. Roles are stated exactly; system
diagrams are labelled as diagrams, never presented as photographs.

One design system for every page: tokens live in the `design` section of
`data.json` (colour light/dark, type, spacing, radius, layout), rendered as
CSS custom properties in the shared `assets/site.css` plus
`design-tokens.json` for machines. Components use `var(--...)` only — no
colour, font or size literals outside the token block, no per-page styles.

Site structure (one chrome: same header/nav, hero, sections, contact band and
footer on every page; nav defined once in the `site` section of `data.json`):
`/` home (positioning, selected work, highlights, about), `/work/` portfolio,
`/work/immersia/` case study, `/cv/` curriculum vitae (`/profile/` redirects
there). Future sections (press, videos, notes) plug into the same nav and
chrome; they are not published until they have real content.

The A2A worker (eloi-a2a, source in `a2a/`) serves this repo's
`agent-card.json` directly; it holds no copy and takes no messages. The MCP worker (eloi-mcp, `mcp/worker.mjs` + `core.mjs`)
serves the generated `mcp/canon.json` as tools + resources; its endpoint is
declared in `data.json` (`mcp.endpoint`) and advertised by `generate.py`. Product cards live in their product repos.
Private canon lives in `eloigerard/perso`; nothing is committed there
without showing Eloi the content first.
