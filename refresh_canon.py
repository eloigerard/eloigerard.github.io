#!/usr/bin/env python3
"""Refresh canon/site.json, the committed public snapshot of the career canon.

The factual content of this site lives in the private canon repo
(eloigerard/perso, career/build/site.json). This public repo never fetches
that private repo at runtime and holds no token: a filtered snapshot is
committed here and generate.py resolves data.json references against it.

Usage (on Eloi's Mac, where both clones live):
    python3 refresh_canon.py                 # reads ~/Developer/perso
    python3 refresh_canon.py --perso PATH    # explicit perso clone
    python3 refresh_canon.py --source PATH --commit SHA   # explicit file

The snapshot keeps only what the site renders, with public fields only:
works referenced from data.json, positions, education, awards, skills,
testimonials, ready press, referenced events, media metadata (no internal
paths) and referenced logos. Forbidden or internal material is dropped and
reported: unverified works (ECRU, AIIB, 46,xx), Puppedy, US Ghost
Adventures, internal summaries/notes, prices, private data. Re-running
with an unchanged canon leaves canon/site.json byte-identical (idempotent).
After refreshing: python3 generate.py && python3 validate.py
"""
import argparse, datetime, hashlib, json, pathlib, re, subprocess, sys, unicodedata

HERE = pathlib.Path(__file__).parent
OUT = HERE / "canon" / "site.json"

# Never published on personal surfaces (Eloi, 2026-12-31).
FORBIDDEN_WORKS = {"work:ecru-xintiandi", "work:aiib-ar-rfp",
                   "work:film-46-xx", "work:puppedy"}
FORBIDDEN_LOGOS = {"aiib", "us-ghost-adventures"}
FORBIDDEN_STRINGS = ["Puppedy", "ECRU", "AIIB", "46,xx", "US Ghost",
                     "docs.google.com"]


def slug(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def refs_in_data():
    """Canon ids referenced from data.json (canon_ref / canon_id / logo_ref)."""
    data = json.loads((HERE / "data.json").read_text())
    found = set()
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("canon_ref", "canon_id", "logo_ref") and isinstance(v, str):
                    found.add(v)
                elif k in ("canon_refs", "logo_refs") and isinstance(v, list):
                    found.update(x for x in v if isinstance(x, str))
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(data)
    return found


def pick(obj, keys):
    return {k: obj[k] for k in keys if k in obj and obj[k] not in (None, [], "")}


def build_snapshot(src, refs):
    excluded = []
    works = []
    for w in src["works"]:
        if w["id"] in FORBIDDEN_WORKS:
            excluded.append(w["id"]); continue
        if w["id"] not in refs and not w.get("featured"):
            continue
        works.append(pick(w, ["id", "title", "type", "client", "brand", "role",
                              "start", "end", "location", "featured", "links",
                              "awards", "press_ids"]))
    positions = [dict(id="position:" + slug(p["name"]),
                      **pick(p, ["name", "position", "startDate", "endDate", "location"]))
                 for p in src["positions"]]
    education = [dict(id="education:" + slug(e["institution"]),
                      **pick(e, ["institution", "area", "studyType", "startDate", "endDate"]))
                 for e in src["education"]]
    awards = [{"id": "award:" + slug(a)[:48], "text": a} for a in src["awards"]]
    skills = [{"id": "skill:" + slug(s["name"]), "name": s["name"],
               "keywords": [re.sub(r"\s*[—(].*per Eloi statement.*$", "", k).strip()
                            for k in s["keywords"]]}
              for s in src["skills"]]
    testimonials = [pick(t, ["id", "person_id", "role", "org", "quote", "date",
                             "language", "work_ids", "kind"])
                    for t in src["testimonials"]]
    for t in testimonials:  # internal source documents are never published
        if t.get("url") and "docs.google.com" in t["url"]:
            del t["url"]
    press = [pick(p, ["id", "date", "type", "outlet", "title", "url",
                      "language", "work_ids"]) for p in src["press"]]
    events = [pick(e, ["id", "title", "type", "start", "city", "role", "work_ids"])
              for e in src["events"] if e["id"] in refs]
    media = [pick(m, ["id", "kind", "dims", "role", "credit", "rights",
                      "publish", "work_ids", "event_ids"])
             for m in src["media"]
             if m.get("publish") == "ready"
             and "pricing" not in (m.get("id", "") + m.get("role", ""))
             and not (set(m.get("work_ids", [])) & FORBIDDEN_WORKS)]
    logos = {}
    for key, logo in src["logos"].items():
        if key in FORBIDDEN_LOGOS:
            excluded.append("logo:" + key); continue
        if "logo:" + key in refs:
            logos[key] = pick(logo, ["name", "svg", "image", "source"])
    people = [pick(p, ["id", "name", "role", "org"]) for p in src["people"]]
    snap = {"works": works, "events": events, "people": people, "media": media,
            "press": press, "testimonials": testimonials, "positions": positions,
            "skills": skills, "education": education, "awards": awards,
            "logos": logos}
    blob = json.dumps(snap, ensure_ascii=False)
    for bad in FORBIDDEN_STRINGS:
        if bad in blob:
            sys.exit(f"refresh_canon: forbidden string {bad!r} would enter the "
                     "snapshot; fix the canon export or the filter, not published")
    return snap, excluded


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--perso", default=str(pathlib.Path.home() / "Developer" / "perso"),
                    help="perso clone (default ~/Developer/perso)")
    ap.add_argument("--source", help="explicit site.json path (overrides --perso)")
    ap.add_argument("--commit", help="perso commit (default: git HEAD of the clone)")
    args = ap.parse_args()

    perso = pathlib.Path(args.perso).expanduser()
    source = pathlib.Path(args.source).expanduser() if args.source \
        else perso / "career" / "build" / "site.json"
    if not source.exists():
        sys.exit(f"refresh_canon: source not found: {source}")
    raw = source.read_bytes()
    src = json.loads(raw)
    commit = args.commit
    if not commit:
        try:
            commit = subprocess.run(
                ["git", "-C", str(perso), "rev-parse", "HEAD"],
                capture_output=True, text=True, timeout=20).stdout.strip()
        except Exception:
            commit = ""
    if not re.fullmatch(r"[0-9a-f]{7,40}", commit or ""):
        sys.exit("refresh_canon: cannot determine perso commit; pass --commit")

    snap, excluded = build_snapshot(src, refs_in_data())
    provenance = {
        "source_repo": "eloigerard/perso",
        "source_path": "career/build/site.json",
        "source_commit": commit,
        "source_generated": src.get("meta", {}).get("generated"),
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "imported_at": datetime.date.today().isoformat(),
        "filter": ("public subset rendered by this site; forbidden/internal "
                   "material dropped (see refresh_canon.py)"),
        "counts": {k: len(v) for k, v in snap.items()},
    }
    # Idempotence: unchanged source keeps the previous import date.
    if OUT.exists():
        old = json.loads(OUT.read_text())
        old_prov = old.get("provenance", {})
        if old_prov.get("source_sha256") == provenance["source_sha256"] \
                and old_prov.get("source_commit") == commit:
            provenance["imported_at"] = old_prov.get("imported_at",
                                                     provenance["imported_at"])
    doc = {"provenance": provenance, **snap}
    text = json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
    if OUT.exists() and OUT.read_text() == text:
        print("canon/site.json unchanged (idempotent):",
              commit[:7], provenance["counts"])
        return
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text)
    print("canon/site.json refreshed from", commit[:7], provenance["counts"])
    if excluded:
        print("excluded (forbidden):", ", ".join(sorted(excluded)))


if __name__ == "__main__":
    main()
