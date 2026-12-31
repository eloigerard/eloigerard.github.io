# eloigerard.github.io — canonical public profile

Two layers, generated artifacts. Facts live in the private career canon
(`eloigerard/perso`, `career/build/site.json`) and reach this public repo only
as the committed, filtered snapshot `canon/site.json` (public fields only,
provenance with source commit and hash; never a runtime fetch of the private
repo, never a token). `data.json` is the site layer: design tokens, menu and
stations, editorial copy, configured illustrations, SEO and display wording.
Entries carrying a `canon_ref` are resolved against the snapshot at build
time; a missing id fails the build. To refresh after a canon change, on the
Mac where both clones live:

    python3 refresh_canon.py   # reads ~/Developer/perso, rewrites canon/site.json
    python3 generate.py
    python3 validate.py

`refresh_canon.py` is idempotent: an unchanged canon leaves the snapshot
byte-identical. Forbidden or internal material (unverified works, Puppedy,
US Ghost Adventures, internal notes, prices, private data) is dropped by the
filter and checked again by the validator. Do not hand-edit generated
artifacts, the snapshot, or the profile README mirror.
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
Only public information lives in this repo; nothing private is published here.
