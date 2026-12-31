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
testimonials, ready press, referenced events, referenced media and logos.
Media selection (Eloi, 2026-12-31): publish ready OR candidate, rights
own only, referenced from data.json illustrations/logo_rows; files are
copied optimised into assets/canon/ (WebP, EXIF stripped) and logos into
assets/logos/, so the public site never hotlinks or reads the private
repo at runtime. Internal source paths never enter the snapshot. Forbidden or internal material is dropped and
reported: unverified works (ECRU, AIIB, 46,xx), Puppedy, US Ghost
Adventures, internal summaries/notes, prices, private data. Re-running
with an unchanged canon leaves canon/site.json byte-identical (idempotent).
After refreshing: python3 generate.py && python3 validate.py
"""
import argparse, datetime, hashlib, io, json, pathlib, re, subprocess, sys, unicodedata, urllib.request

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
                if k in ("canon_ref", "canon_id", "logo_ref", "media_ref") and isinstance(v, str):
                    found.add(v)
                elif k in ("canon_refs", "logo_refs", "media_refs") and isinstance(v, list):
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


IMAGE_KINDS = {"photo", "cover", "screenshot", "frame", "still", "graphic", "logo"}
HOUSE_LOGO_NAMES = [("immersia", "Immersia"), ("city-layer", "City Layer Tours"),
                    ("crowsnest", "CrowsNest XR"), ("end-", "END Entertainment")]


def parse_model_media(path):
    """Read career/model/media.yaml items without a yaml dependency."""
    try:
        import yaml  # type: ignore
        return yaml.safe_load(path.read_text())["items"]
    except Exception:
        pass
    items, cur, list_key = [], None, None
    for line in path.read_text().splitlines():
        m = re.match(r"^- id: (.+)$", line)
        if m:
            cur = {"id": m.group(1).strip()}; items.append(cur); list_key = None
            continue
        if cur is None:
            continue
        m = re.match(r"^  ([a-z_]+): ?(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val == "":
                cur[key] = []; list_key = key
            else:
                cur[key] = val.strip("'\""); list_key = None
            continue
        m = re.match(r"^  - (.+)$", line)
        if m and list_key:
            cur[list_key].append(m.group(1).strip())
    return items


def optimise_image(src_path, out_path, max_w=1200, logo=False):
    """Copy an image optimised, EXIF stripped. Returns (w, h)."""
    from PIL import Image, ImageOps
    img = ImageOps.exif_transpose(Image.open(src_path))
    if logo:
        img = img.convert("RGBA")
        if img.width > 600:
            img = img.resize((600, round(img.height * 600 / img.width)))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, "PNG", optimize=True)
    else:
        img = img.convert("RGB")
        if img.width > max_w:
            img = img.resize((max_w, round(img.height * max_w / img.width)))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, "WEBP", quality=76, method=6)
    return img.width, img.height


def logo_treatment(path):
    """How a logo reads on the D9 black ground."""
    if path.suffix.lower() == ".svg":
        return "silhouette"
    try:
        from PIL import Image
        img = Image.open(path).convert("RGBA")
        alpha = img.getchannel("A")
        if alpha.getextrema()[0] < 250:
            return "silhouette"
        corners = [img.getpixel((0, 0)), img.getpixel((img.width - 1, 0)),
                   img.getpixel((0, img.height - 1))]
        lum = sum(sum(c[:3]) / 3 for c in corners) / len(corners)
        return "invert" if lum > 110 else "natural"
    except Exception:
        return "natural"


def fetch_logo(url, out_base):
    for ext in (".svg", ".png"):
        out = out_base.with_suffix(ext)
        if out.exists() and out.stat().st_size > 0:
            head = out.read_bytes()[:8]
            if (ext == ".svg") == (b"<" in head):
                return out
            out.unlink()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 eloigerard-site-refresh"})
    raw = urllib.request.urlopen(req, timeout=30).read()
    ext = ".png" if raw[:8] == b"\x89PNG\r\n\x1a\n" else ".svg"
    out = out_base.with_suffix(ext)
    out.parent.mkdir(parents=True, exist_ok=True)
    if ext == ".svg":
        text = raw.decode("utf-8", "replace")
        text = re.sub(r"<script.*?</script>", "", text, flags=re.S | re.I)
        out.write_text(text)
    else:
        from PIL import Image
        img = Image.open(io.BytesIO(raw)).convert("RGBA")
        if img.width > 600:
            img = img.resize((600, round(img.height * 600 / img.width)))
        img.save(out, "PNG", optimize=True)
    return out


def build_snapshot(src, refs, model_media=(), perso_root=None):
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
    work_titles = {w["id"]: w.get("title", "") for w in src["works"]}
    media = []
    wanted_media = {r for r in refs if r.startswith("media:")}
    by_id = {m["id"]: m for m in model_media}
    for mid in sorted(wanted_media):
        m = by_id.get(mid)
        if m is None:
            sys.exit(f"refresh_canon: referenced media absent from model: {mid}")
        if m.get("rights") != "own" or m.get("publish") not in ("ready", "candidate"):
            sys.exit(f"refresh_canon: media not own ready/candidate: {mid} "
                     f"rights={m.get('rights')} publish={m.get('publish')}")
        if m.get("kind") not in IMAGE_KINDS or not m.get("path"):
            sys.exit(f"refresh_canon: media not a displayable image: {mid}")
        if "pricing" in (mid + str(m.get("role", ""))) or \
                set(m.get("work_ids", [])) & FORBIDDEN_WORKS:
            sys.exit(f"refresh_canon: forbidden media referenced: {mid}")
        src_file = (perso_root / m["path"]).resolve() if perso_root else None
        if src_file is None or not src_file.exists():
            sys.exit(f"refresh_canon: media file missing: {mid} {m['path']}")
        slug_id = slug(mid.split(":", 1)[1])
        if m.get("kind") == "logo" and src_file.suffix.lower() == ".svg":
            out = HERE / "assets" / "logos" / (slug_id + ".svg")
            out.parent.mkdir(parents=True, exist_ok=True)
            text = re.sub(r"<script.*?</script>", "",
                          src_file.read_text(errors="replace"), flags=re.S | re.I)
            if not out.exists() or out.read_text() != text:
                out.write_text(text)
            dims = m.get("dims", "")
        elif m.get("kind") == "logo":
            out = HERE / "assets" / "logos" / (slug_id + ".png")
            w, h = optimise_image(src_file, out, logo=True)
            dims = f"{w}x{h}"
        else:
            out = HERE / "assets" / "canon" / (slug_id + ".webp")
            w, h = optimise_image(src_file, out)
            dims = f"{w}x{h}"
        entry = pick(m, ["id", "kind", "role", "credit", "rights", "publish",
                         "work_ids", "event_ids"])
        entry["dims"] = dims
        entry["file"] = str(out.relative_to(HERE))
        title = next((work_titles.get(w, "") for w in m.get("work_ids", [])
                      if work_titles.get(w)), "")
        role = str(m.get("role", "")).replace("-", " ").replace("_", " ")
        entry["alt"] = (f"{title} — {role}" if title and role else title or role
                        or "Canon media")
        if m.get("kind") == "logo":
            entry["name"] = next((n for k, n in HOUSE_LOGO_NAMES if k in mid),
                                 "Logo")
            entry["treatment"] = logo_treatment(out)
        media.append(entry)
    logos = {}
    for key, logo in src["logos"].items():
        if key in FORBIDDEN_LOGOS:
            excluded.append("logo:" + key); continue
        if "logo:" + key in refs:
            url = logo.get("svg") or logo.get("image")
            out = fetch_logo(url, HERE / "assets" / "logos" / key)
            entry = pick(logo, ["name", "source"])
            entry["file"] = str(out.relative_to(HERE))
            entry["treatment"] = logo_treatment(out)
            logos[key] = entry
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

    model_path = perso / "career" / "model" / "media.yaml"
    model_media = parse_model_media(model_path) if model_path.exists() else []
    snap, excluded = build_snapshot(src, refs_in_data(), model_media, perso)
    keep = {m["file"] for m in snap["media"]} | \
           {l["file"] for l in snap["logos"].values()}
    for folder in (HERE / "assets" / "canon", HERE / "assets" / "logos"):
        if folder.exists():
            for f in folder.iterdir():
                if f.is_file() and str(f.relative_to(HERE)) not in keep:
                    f.unlink()
    provenance = {
        "source_repo": "eloigerard/perso",
        "source_path": "career/build/site.json",
        "source_commit": commit,
        "source_generated": src.get("meta", {}).get("generated"),
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "imported_at": datetime.date.today().isoformat(),
        "filter": ("public subset rendered by this site; media ready/candidate "
                   "rights own only (Eloi 2026-12-31), files optimised into "
                   "assets/canon + assets/logos; forbidden/internal material "
                   "dropped (see refresh_canon.py)"),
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
