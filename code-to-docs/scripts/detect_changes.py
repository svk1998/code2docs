#!/usr/bin/env python3
"""Tell which doc pages are stale after code changes.

Compares the baseline (the scan the docs were last finalized against,
.codedocs/baseline.json) with a fresh scan (.codedocs/manifest.json), then maps
changes to pages using .codedocs/pages.json (written by finalize_docs.py).

Run scan_repo.py first so manifest.json is current.

Reports:
  - added / removed / modified code files, with symbol-level changes
    (added, removed, signature changed) and entry-point / env-var changes
  - changed build, config, schema and env-example files
  - pages to update, each with the reasons
  - new files no page covers yet (decide: new feature, existing feature, or code map only)

Usage:
  python3 detect_changes.py <repo> [--json]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path


def flatten(outline):
    for it in outline or []:
        yield it
        yield from flatten(it.get("children"))


def sym_map(f: dict) -> dict:
    return {f"{s['kind']}:{s['name']}": s.get("signature", "") for s in flatten(f["outline"])
            if s["kind"] not in ("variable",)}


def ep_key(e: dict) -> str:
    if e["type"] == "http":
        return f"http {e.get('method') or ''} {e.get('route')}".strip()
    return f"{e['type']} {e['path']} {e['text'][:60]}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON instead of markdown")
    a = ap.parse_args(argv)
    repo = Path(a.repo).resolve()
    cd = repo / ".codedocs"
    try:
        base = json.loads((cd / "baseline.json").read_text())
    except FileNotFoundError:
        print("No .codedocs/baseline.json - docs were never finalized. Generate docs from scratch instead.")
        return 2
    try:
        cur = json.loads((cd / "manifest.json").read_text())
    except FileNotFoundError:
        print("No .codedocs/manifest.json - run scan_repo.py first.")
        return 2
    pages = json.loads((cd / "pages.json").read_text()) if (cd / "pages.json").exists() else {}

    bf = {f["path"]: f for f in base["files"]}
    cf = {f["path"]: f for f in cur["files"]}
    added = sorted(set(cf) - set(bf))
    removed = sorted(set(bf) - set(cf))
    modified = sorted(p for p in set(bf) & set(cf) if bf[p]["sha"] != cf[p]["sha"])

    details = {}
    for p in modified:
        old, new = sym_map(bf[p]), sym_map(cf[p])
        d = {"symbols_added": sorted(k.split(":", 1)[1] for k in set(new) - set(old)),
             "symbols_removed": sorted(k.split(":", 1)[1] for k in set(old) - set(new)),
             "signatures_changed": sorted(k.split(":", 1)[1] for k in set(old) & set(new) if old[k] != new[k])}
        oe = {ep_key({**e, "path": p}) for e in bf[p]["entry_points"]}
        ne = {ep_key({**e, "path": p}) for e in cf[p]["entry_points"]}
        d["entry_points_added"], d["entry_points_removed"] = sorted(ne - oe), sorted(oe - ne)
        ov = {e["name"] for e in bf[p]["env_vars"]}
        nv = {e["name"] for e in cf[p]["env_vars"]}
        d["env_added"], d["env_removed"] = sorted(nv - ov), sorted(ov - nv)
        d["body_only"] = not any(d[k] for k in d)
        details[p] = d

    ba, ca = base.get("aux_hashes", {}), cur.get("aux_hashes", {})
    aux_changed = sorted(p for p in set(ba) | set(ca) if ba.get(p) != ca.get(p))

    # ---------------------------------------------------------------- map to pages
    reasons: dict[str, list[str]] = defaultdict(list)
    strong: set[str] = set()   # pages very likely stale
    page_text = {}
    for page in pages:
        try:
            page_text[page] = (repo / page).read_text(errors="replace")
        except OSError:
            page_text[page] = ""

    def mentions(page: str, names: list[str]) -> list[str]:
        import re as _re
        t = page_text.get(page, "")
        return [n for n in names if _re.search(r"\b" + _re.escape(n) + r"\b", t)]
    src_to_pages = defaultdict(list)
    for page, info in pages.items():
        for s in info.get("sources", []):
            src_to_pages[s].append(page)

    def page_named(suffix: str) -> str | None:
        return next((p for p in pages if p.endswith(suffix)), None)

    for p in modified:
        d = details[p]
        why = "body changed" if d["body_only"] else ", ".join(
            f"{k.replace('_', ' ')}: {', '.join(v)}" for k, v in d.items() if isinstance(v, list) and v)
        gone = d["symbols_removed"] + d["signatures_changed"] + d["env_removed"]
        for page in src_to_pages.get(p, []):
            hit = mentions(page, gone)
            if hit:
                strong.add(page)
                reasons[page].append(f"{p}: page mentions changed/removed {', '.join(hit)}")
            else:
                reasons[page].append(f"{p} modified ({why})")
    for p in removed:
        for page in src_to_pages.get(p, []):
            reasons[page].append(f"{p} was removed (links will break)")
            strong.add(page)
    for p in aux_changed:
        for page in src_to_pages.get(p, []):
            reasons[page].append(f"{p} changed")

    ep_change = any(details[p]["entry_points_added"] or details[p]["entry_points_removed"] for p in modified) or \
        any(cf[p]["entry_points"] for p in added) or any(bf[p]["entry_points"] for p in removed)
    env_change = any(details[p]["env_added"] or details[p]["env_removed"] for p in modified) or \
        any(cf[p]["env_vars"] for p in added) or any(bf[p]["env_vars"] for p in removed) or \
        any(p in [e["path"] for e in cur.get("env_examples", [])] for p in aux_changed)
    schema_change = any(p in cur.get("schema_files", []) or p in base.get("schema_files", []) for p in aux_changed) \
        or any(cf[p]["kind"] == "schema" for p in added + modified if p in cf)
    build_change = any(p in cur.get("build_files", []) or p in base.get("build_files", []) for p in aux_changed)

    for flag, suffixes, why in ((ep_change, ("api.md", "features/README.md"), "entry points added/removed"),
                                (env_change, ("configuration.md",), "environment variables changed"),
                                (schema_change, ("data-model.md",), "schema/migration files changed"),
                                (build_change, ("getting-started.md",), "build/run/CI files changed"),
                                (bool(added or removed), ("code-map.md",), "files added or removed")):
        if flag:
            for sfx in suffixes:
                pg = page_named(sfx)
                if pg:
                    reasons[pg].append(why)
                    strong.add(pg)

    covered = set(src_to_pages)
    uncovered_new = [p for p in added if cf[p]["kind"] == "source" and not cf[p]["trivial"] and p not in covered]
    if reasons:
        top = page_named("docs/README.md") or page_named("README.md")
        if top and top not in reasons and (ep_change or uncovered_new):
            reasons[top].append("overview may need the new capability mentioned")
            strong.add(top)

    result = {
        "baseline_commit": (base.get("git") or {}).get("short"), "current_commit": (cur.get("git") or {}).get("short"),
        "added": added, "removed": removed, "modified": modified, "details": details, "aux_changed": aux_changed,
        "pages_likely_stale": {k: v for k, v in sorted(reasons.items()) if k in strong},
        "pages_to_skim": {k: v for k, v in sorted(reasons.items()) if k not in strong},
        "uncovered_new_files": uncovered_new,
    }
    if a.json:
        print(json.dumps(result, indent=1))
        return 0

    out = [f"# Changes since docs were generated ({result['baseline_commit']} → {result['current_commit']})", ""]
    if not (added or removed or modified or aux_changed):
        out.append("No code changes since the docs were last finalized. Nothing to update.")
        print("\n".join(out))
        return 0
    if base.get("git") and cur.get("git") and base["git"]["commit"] != cur["git"]["commit"]:
        try:
            log = subprocess.run(["git", "log", "--oneline", f"{base['git']['commit']}..{cur['git']['commit']}"],
                                 cwd=repo, capture_output=True, text=True, timeout=30).stdout.strip()
            if log:
                out += ["## Commits", "```", *log.splitlines()[:40], "```", ""]
        except Exception:
            pass
    out.append(f"## Code files: {len(added)} added, {len(removed)} removed, {len(modified)} modified")
    for p in added:
        out.append(f"- ➕ `{p}`" + (" (trivial)" if cf[p]["trivial"] else ""))
    for p in removed:
        out.append(f"- ➖ `{p}`")
    for p in modified:
        d = details[p]
        bits = [f"{k.replace('_', ' ')}: {', '.join(v)}" for k, v in d.items() if isinstance(v, list) and v]
        out.append(f"- ✏️ `{p}` — " + ("; ".join(bits) if bits else "implementation changed, same symbols"))
    if aux_changed:
        out += ["", "## Build / config / schema files changed"] + [f"- `{p}`" for p in aux_changed]
    def render(title: str, keys: list[str], note: str):
        nonlocal out
        out += ["", title, note]
        if not keys:
            out.append("_None._")
        for page in keys:
            out.append(f"- `{page}`")
            out += [f"  - {r}" for r in dict.fromkeys(reasons[page])]

    render("## Pages likely stale", sorted(k for k in reasons if k in strong),
           "These reference removed or changed symbols, or cover a category that changed (API, config, schema, "
           "build, file list). Update them.")
    render("## Pages to skim", sorted(k for k in reasons if k not in strong),
           "These link files that changed, but nothing they mention was removed or re-signed. Read the diff; "
           "most need no edit or just a new line.")
    if uncovered_new:
        out += ["", "## New files no page covers yet",
                "Decide for each: part of an existing feature, a new feature page, or code map only."]
        out += [f"- `{p}`" for p in uncovered_new]
    out += ["", "Body-only changes may not change the docs at all: read the diff, and only edit a page when what it "
                "says is no longer true. Then run finalize_docs.py --fix."]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
