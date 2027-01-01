# AGENTS.md — working rules for coding agents

Public site of Eloi Gerard, generated from private canon facts. Read
README.md before touching anything.

- Facts live in the private career canon and reach this repo only as the
  committed, filtered snapshot `canon/site.json`. Never fetch the private
  repo at runtime, never add a token, never publish private data.
- Never hand-edit generated artifacts, the snapshot, or the profile
  README mirror. Edit `data.json`, `generate.py`, `validate.py`,
  `refresh_canon.py` or `assets/`, then run `python3 generate.py` and
  `python3 validate.py`, and commit the regenerated output.
- No commercial offers, no pricing, no plain-text email address.
- Positioning is decided by Eloi, not by agents: title "Creative
  Technologist — XR, smart glasses & AI agents", master line "Designing
  for shared attention". Do not change positioning, roles, metrics or
  dates without a sourced instruction in the issue.
- Merging to `main` deploys production. Open a pull request, never
  merge it yourself.
- Context discipline: targeted searches, partial reads, never dump
  whole files or trees into context. Smallest change that does the job.
