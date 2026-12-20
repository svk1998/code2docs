#!/usr/bin/env python3
"""Check, index and stamp the generated docs so they are safe to commit.

What it does (in order):
  1. Link check   - every relative link resolves; .md anchors match a heading;
                    code links like ../src/app.py#L42 point inside the file.
  2. Symbol check - a code link whose text names a symbol (`predict`, `Repo.save()`)
                    must land on that symbol's line in the current scan.
                    --fix rewrites drifted line anchors automatically.
  3. Mermaid lint - catches syntax GitHub's renderer rejects (unknown diagram
                    type, unquoted labels with parentheses, `end` as a node id).
  4. Leftovers    - template placeholders and TODO markers still in pages.
  5. Coverage     - important files, entry points and env vars the docs never mention.
  6. Indexes      - regenerates the table of contents between
                    <!-- codedocs:toc:start/end --> in docs/README.md and the page
                    lists between <!-- codedocs:index:start/end --> in folder READMEs.
  7. Stamps       - footer with commit + date on generated pages
                    (pages carrying <!-- codedocs:generated -->), refreshed only when
                    the page's content changed since the last run.
  8. Baseline     - writes .codedocs/pages.json (page -> source files) and copies
                    manifest.json to baseline.json, so detect_changes.py can later
                    tell which pages a code change affects.

Pages without <!-- codedocs:generated --> belong to a human: --fix never edits them,
and their problems are reported as warnings so they can't block the baseline.

Steps 6-8 are skipped with --check-only. Exit code 1 if any errors remain.

Usage:
  python3 finalize_docs.py <repo> [--docs-dir docs] [--fix] [--check-only]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path, PurePosixPath

GEN_MARK = "<!-- codedocs:generated -->"
FOOT_START, FOOT_END = "<!-- codedocs:footer:start -->", "<!-- codedocs:footer:end -->"
TOC_START, TOC_END = "<!-- codedocs:toc:start -->", "<!-- codedocs:toc:end -->"
IDX_START, IDX_END = "<!-- codedocs:index:start -->", "<!-- codedocs:index:end -->"
GAPS_START, GAPS_END = "<!-- codedocs:gaps:start -->", "<!-- codedocs:gaps:end -->"
GAP_RE = re.compile(r"^>\s*(📝|⚠️)\s*\*\*(Needs input|Unclear):\*\*\s*(.*)$")

LINK_RE = re.compile(r"(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
HTML_ANCHOR_RE = re.compile(r"<a\s+(?:id|name)=\"([^\"]+)\"", re.I)
LINE_ANCHOR_RE = re.compile(r"^L(\d+)(?:C\d+)?(?:-L(\d+)(?:C\d+)?)?$")
SYMBOL_TEXT_RE = re.compile(r"^`([A-Za-z_~$][\w$~]*(?:(?:\.|::|#)[A-Za-z_~$][\w$~]*)*)(?:\(.*\))?`$")
MERMAID_TYPES = ("flowchart", "graph", "sequenceDiagram", "classDiagram", "stateDiagram", "stateDiagram-v2",
                 "erDiagram", "journey", "gantt", "pie", "mindmap", "timeline", "gitGraph", "quadrantChart",
                 "requirementDiagram", "C4Context", "C4Container", "C4Component", "C4Dynamic", "C4Deployment",
                 "sankey-beta", "xychart-beta", "block-beta", "architecture-beta", "packet-beta", "kanban")
CODE_EXTS = {"py", "pyi", "go", "rs", "java", "kt", "kts", "scala", "js", "jsx", "mjs", "ts", "tsx", "c", "h", "cc",
             "cpp", "hpp", "cs", "rb", "php", "swift", "m", "mm", "dart", "sql", "sh", "proto", "vue", "md",
             "yml", "yaml", "json", "toml", "cfg", "ini", "txt", "gradle", "xml"}
PLACEHOLDER_RE = re.compile(r"\{\{[^}]+\}\}|<!--\s*TODO\b|\bTODO\(codedocs\)|\[TBD\]|\bLorem ipsum\b", re.I)


# --------------------------------------------------------------------------- file helpers
def read_text(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def write_text(p: Path, text: str) -> None:
    """UTF-8 with LF endings, via a temp file so a failed write can't leave the page empty."""
    tmp = p.with_name(p.name + ".codedocs-tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, p)


def body_sha(text: str) -> str:
    """Hash of a page without its footer, to tell whether the content changed since it was stamped."""
    body = re.sub(re.escape(FOOT_START) + r".*?" + re.escape(FOOT_END), "", text, flags=re.S)
    return hashlib.sha1(body.rstrip().encode("utf-8")).hexdigest()[:12]


# --------------------------------------------------------------------------- markdown helpers
def split_fences(text: str) -> list[tuple[str, str | None, int]]:
    """Return [(chunk, fence_lang_or_None, start_line)] alternating prose and fenced blocks."""
    out, buf, lang, start = [], [], None, 1
    in_fence, fence = False, ""
    for i, line in enumerate(text.splitlines(keepends=True), 1):
        m = re.match(r"^\s{0,3}(`{3,}|~{3,})\s*([\w+-]*)", line)
        if not in_fence and m:
            out.append(("".join(buf), None, start))
            buf, in_fence, fence, lang, start = [line], True, m.group(1), (m.group(2) or "").lower(), i
        elif in_fence and re.match(r"^\s{0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*$", line):
            buf.append(line)
            out.append(("".join(buf), lang, start))
            buf, in_fence, lang, start = [], False, None, i + 1
        else:
            buf.append(line)
    out.append(("".join(buf), lang if in_fence else None, start))
    return out


def strip_inline_code(line: str) -> str:
    return re.sub(r"(`+)(?:(?!\1).)+\1", lambda m: " " * len(m.group(0)), line)


def gh_slug(text: str) -> str:
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)      # links -> text
    t = re.sub(r"<[^>]+>", "", t)                            # html tags
    t = t.replace("`", "").strip().lower()
    t = re.sub(r"[^\w\- ]", "", t)                           # GitHub keeps letters, digits, _, -, space
    return t.replace(" ", "-")


def headings_and_anchors(text: str) -> set[str]:
    slugs, counts = set(), defaultdict(int)
    for chunk, lang, _ in split_fences(text):
        if lang is not None:
            continue
        for line in chunk.splitlines():
            m = HEADING_RE.match(line)
            if m:
                s = gh_slug(m.group(2))
                n = counts[s]
                slugs.add(s if n == 0 else f"{s}-{n}")
                counts[s] += 1
            for a in HTML_ANCHOR_RE.findall(line):
                slugs.add(a)
    return slugs


def iter_links(text: str):
    """Yield (line_no, start_col, end_col, is_image, link_text, target) outside code."""
    for chunk, lang, start in split_fences(text):
        if lang is not None:
            continue
        for off, line in enumerate(chunk.splitlines()):
            clean = strip_inline_code(line)
            for m in LINK_RE.finditer(clean):
                # recover original text (link text may contain backticked symbols)
                orig = line[m.start():m.end()]
                om = LINK_RE.match(orig)
                if not om:
                    continue
                yield start + off, m.start(), m.end(), bool(om.group(1)), om.group(2), om.group(3)


def title_and_blurb(text: str) -> tuple[str | None, str | None]:
    """Page title (first H1) and the first sentence of the first prose paragraph after it."""
    title, blurb = None, None
    prose = "".join(c for c, lang, _ in split_fences(text) if lang is None)
    lines = prose.splitlines()
    for i, l in enumerate(lines):
        m = re.match(r"^#\s+(.*)", l)
        if not m:
            continue
        title = m.group(1).strip()
        para: list[str] = []
        for l2 in lines[i + 1:]:
            s = l2.strip()
            if s.startswith("#"):
                break
            if not s:
                if para:
                    break
                continue
            if not para and s.startswith(("<!--", ">", "|", "![", "- ", "* ", "<sub>", "---", "1. ")):
                continue
            para.append(s)
        if para:
            s = " ".join(para)
            s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
            s = re.split(r"(?<=[.!?])\s", s)[0]
            blurb = s[:160] + ("…" if len(s) > 160 else "")
        break
    return title, blurb


# --------------------------------------------------------------------------- manifest helpers
def defines_symbol(line: str, name: str) -> bool:
    """True if this source line declares `name` (def, class, function, fn, func, const, ...).

    The scan's outline only has top-level symbols and class members, so a function nested in
    another one is missing from it; this lets a link that lands on such a definition stand
    instead of being "fixed" onto an unrelated symbol with the same name elsewhere in the file.
    """
    n = re.escape(name)
    return bool(re.search(
        rf"\b(?:def|class|function\*?|fn|fun|func|sub|interface|struct|enum|trait|type|record|object|module)"
        rf"\s+(?:\([^)]*\)\s*)?{n}\b|\b(?:const|let|var|val)\s+{n}\s*[=:]", line))


def flatten(outline):
    for it in outline or []:
        yield it
        yield from flatten(it.get("children"))


def slim_baseline(m: dict) -> dict:
    """Keep only what detect_changes.py needs, so the committed baseline stays small."""
    def slim_outline(items):
        return [{"kind": i["kind"], "name": i["name"], "signature": i.get("signature", ""),
                 **({"children": slim_outline(i["children"])} if i.get("children") else {})} for i in items or []]
    keep = ("version", "generated_at", "git", "build_files", "config_files", "env_examples",
            "schema_files", "aux_hashes")
    out = {k: m.get(k) for k in keep}
    # the absolute root is machine-specific and would leak a local path into git
    out["repo"] = {k: v for k, v in (m.get("repo") or {}).items() if k != "root"}
    out["files"] = [{"path": f["path"], "sha": f["sha"], "kind": f["kind"], "trivial": f["trivial"],
                     "outline": slim_outline(f["outline"]),
                     "entry_points": [{k: e.get(k) for k in ("type", "method", "route", "text")} for e in f["entry_points"]],
                     "env_vars": [{"name": e["name"]} for e in f["env_vars"]]} for f in m["files"]]
    return out


def load_manifest(repo: Path) -> dict | None:
    p = repo / ".codedocs" / "manifest.json"
    if p.exists():
        return json.loads(read_text(p))
    return None


# --------------------------------------------------------------------------- main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--docs-dir", default="docs")
    ap.add_argument("--fix", action="store_true", help="rewrite drifted code-line anchors to the symbol's current line")
    ap.add_argument("--check-only", action="store_true", help="report only; do not write indexes, stamps or baseline")
    ap.add_argument("--important", type=int, default=15, help="how many top-ranked files must be linked somewhere")
    a = ap.parse_args(argv)

    repo = Path(a.repo).resolve()
    docs = (repo / a.docs_dir).resolve()
    if not docs.is_dir():
        print(f"No docs directory at {docs}", file=sys.stderr)
        return 2
    manifest = load_manifest(repo)
    files_by_path = {f["path"]: f for f in manifest["files"]} if manifest else {}

    errors: list[str] = []
    warnings: list[str] = []
    fixes: list[str] = []
    pages = sorted(p for p in docs.rglob("*.md") if ".codedocs" not in p.parts)
    page_sources: dict[str, set[str]] = {}
    all_text = {}
    linked_code: set[str] = set()

    def rel(p: Path) -> str:
        return p.relative_to(repo).as_posix()

    anchors_cache: dict[Path, set[str]] = {}
    anchors_path = repo / ".codedocs" / "anchors.json"
    old_anchors = json.loads(read_text(anchors_path)) if anchors_path.exists() else {}
    new_anchors: dict[str, str] = {}
    file_lines_cache: dict[Path, list[str]] = {}

    def file_lines(p: Path) -> list[str]:
        if p not in file_lines_cache:
            file_lines_cache[p] = read_text(p).splitlines()
        return file_lines_cache[p]

    def anchors_of(p: Path) -> set[str]:
        if p not in anchors_cache:
            anchors_cache[p] = headings_and_anchors(read_text(p))
        return anchors_cache[p]

    for page in pages:
        text = read_text(page)
        lines = text.splitlines(keepends=True)
        srcs: set[str] = set()
        edits: list[tuple[int, str, str]] = []  # (line_no, old_target, new_target)
        generated = GEN_MARK in text
        fix = a.fix and generated  # never rewrite a human-owned page
        errors_before = len(errors)
        for ln, _, _, is_img, ltext, target in iter_links(text):
            where = f"{rel(page)}:{ln}"
            e0, w0 = len(errors), len(warnings)
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("//"):
                continue  # external / mailto
            path_part, _, anchor = target.partition("#")
            if not path_part:
                if anchor and anchor not in anchors_of(page):
                    errors.append(f"{where}: anchor #{anchor} not found in this page")
                continue
            if path_part.startswith("/"):
                warnings.append(f"{where}: absolute link {target} - use a relative path so it works on GitHub")
                continue
            dest = (page.parent / path_part).resolve()
            try:
                dest_rel = dest.relative_to(repo).as_posix()
            except ValueError:
                errors.append(f"{where}: link leaves the repository: {target}")
                continue
            if not dest.exists():
                errors.append(f"{where}: broken link -> {target}")
                continue
            if dest.is_dir():
                continue
            if dest.suffix.lower() == ".md":
                if anchor and anchor not in anchors_of(dest):
                    errors.append(f"{where}: anchor #{anchor} not found in {dest_rel}")
                continue
            if is_img:
                continue
            # link to a code (or other repo) file
            srcs.add(dest_rel)
            linked_code.add(dest_rel)
            if not anchor:
                continue
            lm = LINE_ANCHOR_RE.match(anchor)
            if not lm:
                if dest.suffix.lower() == ".md" and anchor not in anchors_of(dest):
                    warnings.append(f"{where}: anchor #{anchor} not found in {dest_rel}")
                continue
            start, end = int(lm.group(1)), int(lm.group(2) or lm.group(1))
            flines = file_lines(dest)
            n_lines = len(flines)
            key = f"{rel(page)}|{target}"
            pinned = old_anchors.get(key)
            pin_broken = False
            if pinned is not None and (start > n_lines or flines[start - 1].strip() != pinned):
                # the linked line changed or moved: find the pinned text again
                hits = [i + 1 for i, l in enumerate(flines) if l.strip() == pinned]
                if hits:
                    best_line = min(hits, key=lambda h: abs(h - start))
                    off = best_line - start
                    new_anchor = f"L{best_line}" + (f"-L{end + off}" if lm.group(2) else "")
                    new_target = f"{path_part}#{new_anchor}"
                    if fix:
                        edits.append((ln, target, new_target))
                        fixes.append(f"{where}: {target} -> {new_target} (linked line moved)")
                        new_anchors[f"{rel(page)}|{new_target}"] = pinned
                        continue
                    errors.append(f"{where}: linked line moved {off:+d} to L{best_line} (run with --fix)")
                    continue
                else:
                    pin_broken = True
                    warnings.append(f"{where}: the line {target} pointed to was changed or deleted - check the "
                                    f"claim and the link")
            if start > n_lines or end > n_lines or end < start:
                errors.append(f"{where}: {target} is outside {dest_rel} ({n_lines} lines)")
            elif not fix or pinned is None or flines[start - 1].strip() == pinned:
                new_anchors[key] = flines[start - 1].strip()
            sm = SYMBOL_TEXT_RE.match(ltext.strip())
            if sm and (sm.group(1) == dest.name or re.search(r"\.[A-Za-z]{1,5}$", sm.group(1)) and
                       sm.group(1).rsplit(".", 1)[-1].lower() in CODE_EXTS):
                sm = None  # link text is a file name, not a symbol
            finfo = files_by_path.get(dest_rel)
            if sm and finfo:
                name = re.split(r"\.|::|#", sm.group(1))[-1]
                syms = [s for s in flatten(finfo["outline"]) if s["name"] == name]
                if start <= n_lines and defines_symbol(flines[start - 1], name):
                    pass  # the link lands on a definition of `name` (possibly nested): correct as is
                elif not syms:
                    if pin_broken:
                        errors.append(f"{where}: `{name}` no longer exists in {dest_rel} (removed or renamed) - "
                                      f"update the text and the link")
                    else:
                        warnings.append(f"{where}: `{name}` not found in {dest_rel} outline (renamed/removed, or "
                                        f"not a top-level symbol)")
                else:
                    def on_symbol(sym) -> bool:
                        first = sym["line"] - len(sym.get("decorators") or [])
                        return first <= start <= sym["line"]
                    if not any(on_symbol(x) for x in syms):
                        best = min(syms, key=lambda x: abs(x["line"] - start))
                        off = best["line"] - start
                        new_anchor = f"L{best['line']}"
                        if lm.group(2):
                            new_anchor += f"-L{best['end_line']}" if best.get("end_line") else f"-L{end + off}"
                        new_target = f"{path_part}#{new_anchor}"
                        if fix:
                            edits.append((ln, target, new_target))
                            fixes.append(f"{where}: {target} -> {new_target}")
                            new_anchors.pop(key, None)
                            new_anchors[f"{rel(page)}|{new_target}"] = flines[best["line"] - 1].strip()
                        elif abs(off) > 2:
                            errors.append(f"{where}: `{name}` is at L{best['line']} now, link says #{anchor} "
                                          f"(run with --fix)")
                        else:
                            warnings.append(f"{where}: `{name}` moved {off:+d} line(s) to L{best['line']} "
                                            f"(run with --fix)")
            if len(errors) > e0 + 1 or (len(errors) > e0 and len(warnings) > w0):
                # one message per link: the last error is the most specific (symbol checks run last)
                err = errors[-1]
                if pin_broken and "no longer exists" not in err:
                    err += " - the linked line's text also changed, so check the claim"
                del errors[e0:], warnings[w0:]
                errors.append(err)
        if edits:
            for ln, old, new in edits:
                lines[ln - 1] = lines[ln - 1].replace(f"]({old})", f"]({new})", 1)
            text = "".join(lines)
            write_text(page, text)

        # mermaid lint
        for chunk, lang, start in split_fences(text):
            if lang != "mermaid":
                continue
            body = [l for l in chunk.splitlines()[1:-1]]
            first = next((l.strip() for l in body if l.strip() and not l.strip().startswith("%%")), "")
            if not first.startswith(MERMAID_TYPES):
                errors.append(f"{rel(page)}:{start}: mermaid block starts with '{first[:30]}' - not a diagram type")
            for off, l in enumerate(body, 1):
                if first.startswith(("flowchart", "graph")):
                    if re.search(r"\w\[(?!\")[^\]\"]*[()][^\]\"]*\]", l) or re.search(r"\w\{(?!\")[^}\"]*[()][^}\"]*\}", l):
                        errors.append(f"{rel(page)}:{start + off}: quote mermaid labels containing parentheses, "
                                      f'e.g. A["save()"]')
                    if re.search(r"(^|\s|-->|---)end(\s|$|-->|\[)", l) and not l.strip() == "end":
                        warnings.append(f"{rel(page)}:{start + off}: node id 'end' breaks mermaid flowcharts - rename it")

        for m in PLACEHOLDER_RE.finditer("".join(c for c, lang_, _ in split_fences(text) if lang_ is None)):
            warnings.append(f"{rel(page)}: leftover placeholder '{m.group(0)}'")
        if GEN_MARK in text and not re.search(r"^#\s+\S", text, re.M):
            warnings.append(f"{rel(page)}: no '# Title' heading")
        if not generated and len(errors) > errors_before:
            # a human owns this page: report its problems, but don't let them block the baseline
            warnings += [e.replace(" (run with --fix)", "") + " [human-owned page: tell the user, don't edit]"
                         for e in errors[errors_before:]]
            del errors[errors_before:]
        page_sources[rel(page)] = srcs
        all_text[rel(page)] = text

    # ------------------------------------------------------------------ coverage
    coverage: list[str] = []
    if manifest:
        corpus = "\n".join(all_text.values())
        ranked = sorted([f for f in manifest["files"] if f["kind"] == "source" and not f["trivial"]],
                        key=lambda f: -f["importance"])
        missing = [f["path"] for f in ranked[: a.important] if f["path"] not in linked_code]
        if missing:
            coverage.append("Important files never linked from any page: " + ", ".join(missing))
        unlinked = [f["path"] for f in manifest["files"] if f["kind"] == "source" and f["path"] not in linked_code
                    and f["path"] not in corpus]
        if unlinked:
            coverage.append(f"{len(unlinked)} source files not mentioned anywhere (code-map should at least list "
                            f"them): " + ", ".join(unlinked[:25]) + (" …" if len(unlinked) > 25 else ""))
        eps = [e for e in manifest["entry_points"] if e["type"] in ("http", "main", "cli", "job", "consumer", "rpc")]
        ep_missing = []
        for e in eps:
            if e["type"] == "http" and e.get("route") is not None:
                route = e["route"] or "/"
                if route not in corpus and (e.get("handler") or "\0") not in corpus:
                    ep_missing.append(f"{e.get('method') or ''} {route} ({e['path']}#L{e['line']})".strip())
            elif e["path"] not in linked_code and e["path"] not in corpus:
                ep_missing.append(f"{e['type']} in {e['path']}#L{e['line']}")
        if ep_missing:
            coverage.append("Entry points not documented: " + "; ".join(ep_missing[:30]))
        cfg_page = next((t for p, t in all_text.items() if p.endswith("configuration.md")), None)
        env_names = [n for n, uses in manifest["env_vars"].items() if uses]
        env_text = cfg_page if cfg_page is not None else corpus
        # whole-word match, so PORT isn't "documented" by SUPPORT_EMAIL
        env_missing = [n for n in env_names if not re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", env_text)]
        if env_missing:
            coverage.append(("Env vars missing from configuration.md: " if cfg_page is not None else
                             "Env vars not documented anywhere: ") + ", ".join(env_missing))

    # ------------------------------------------------------------------ indexes, stamps, baseline
    wrote = []
    if not a.check_only:
        cd = repo / ".codedocs"
        old_meta = json.loads(read_text(cd / "pages.json")) if (cd / "pages.json").exists() else {}
        shas: dict[str, str] = {}
        infos = {}
        for page in pages:
            t, b = title_and_blurb(read_text(page))
            infos[page] = (t or page.stem.replace("-", " ").title(), b)

        def entry(target: Path, base: Path) -> str:
            t, b = infos[target]
            link = os.path.relpath(target, base).replace(os.sep, "/")
            return f"- [{t}]({link})" + (f" — {b}" if b else "")

        def replace_block(text: str, start: str, end: str, body: str) -> str:
            pat = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
            return pat.sub(lambda _: f"{start}\n{body}\n{end}", text)

        for page in pages:
            text = read_text(page)
            new = text
            if TOC_START in new and TOC_END in new:
                groups = defaultdict(list)
                for p in pages:
                    if p == page:
                        continue
                    groups[p.parent].append(p)
                body = []
                for folder in sorted(groups, key=lambda d: (d != page.parent, str(d))):
                    items = sorted(groups[folder], key=lambda p: (p.name != "README.md", str(p)))
                    if folder != page.parent:
                        idx = folder / "README.md"
                        label = infos[idx][0] if idx in infos else \
                            folder.relative_to(docs).as_posix().replace("-", " ").replace("/", " / ").capitalize()
                        body.append(f"\n**{label}**\n")
                    body += [entry(p, page.parent) for p in items]
                new = replace_block(new, TOC_START, TOC_END, "\n".join(body).strip("\n"))
            if GAPS_START in new and GAPS_END in new:
                needs, unclear = [], []
                for p in pages:
                    if p == page:
                        continue
                    lines_ = all_text.get(rel(p), read_text(p)).splitlines()
                    for i, l in enumerate(lines_):
                        gm = GAP_RE.match(l.strip())
                        if not gm:
                            continue
                        txt = gm.group(3)
                        j = i + 1
                        while j < len(lines_) and lines_[j].strip().startswith(">") and not GAP_RE.match(lines_[j].strip()):
                            txt += " " + lines_[j].strip().lstrip("> ").strip()
                            j += 1
                        txt = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", txt)
                        txt = re.split(r"(?<=[.!?])\s", txt)[0]
                        txt = txt[:140] + ("…" if len(txt) > 140 else "")
                        link = os.path.relpath(p, page.parent).replace(os.sep, "/")
                        item = f"- [{infos[p][0]}]({link}): {txt}"
                        (needs if gm.group(2) == "Needs input" else unclear).append(item)
                body = []
                if needs:
                    body += [f"**📝 Needs input ({len(needs)})** — only the team can answer these:", ""] + needs
                if unclear:
                    body += ([""] if body else []) + [f"**⚠️ Unclear behaviour ({len(unclear)})** — verified in "
                                                      f"code, possibly unintended:", ""] + unclear
                new = replace_block(new, GAPS_START, GAPS_END, "\n".join(body) or "_None._")
            if IDX_START in new and IDX_END in new:
                sibs = sorted(p for p in pages if p.parent == page.parent and p != page)
                subs = sorted(p for p in pages if p.parent.parent == page.parent and p.name == "README.md")
                body = [entry(p, page.parent) for p in sibs + subs] or ["_No pages yet._"]
                new = replace_block(new, IDX_START, IDX_END, "\n".join(body))
            if GEN_MARK in new and manifest:
                sha = shas[rel(page)] = body_sha(new)
                has_footer = FOOT_START in new and FOOT_END in new
                # restamp only when the content changed, so unchanged pages stay out of the diff
                if not has_footer or old_meta.get(rel(page), {}).get("body_sha") != sha:
                    g = manifest.get("git") or {}
                    commit = f"`{g['short']}`" + (" + uncommitted changes" if g.get("dirty") else "") if g else "a non-git tree"
                    footer = (f"{FOOT_START}\n\n---\n<sub>Generated by code-to-docs from {commit} on "
                              f"{date.today().isoformat()}. Remove the <code>codedocs:generated</code> marker at the top "
                              f"to stop regeneration of this page.</sub>\n{FOOT_END}")
                    if has_footer:
                        new = re.sub(re.escape(FOOT_START) + r".*?" + re.escape(FOOT_END), lambda _: footer, new, flags=re.S)
                    else:
                        new = new.rstrip("\n") + "\n\n" + footer + "\n"
            if new != text:
                write_text(page, new)
                wrote.append(rel(page))

        cd.mkdir(exist_ok=True)
        meta = {rel(p): {"title": infos[p][0], "generated": GEN_MARK in all_text.get(rel(p), ""),
                         "sources": sorted(page_sources.get(rel(p), [])),
                         **({"body_sha": shas[rel(p)]} if rel(p) in shas else {})} for p in pages}
        write_text(cd / "pages.json", json.dumps(meta, indent=1))
        if not errors:
            write_text(cd / "anchors.json", json.dumps(dict(sorted(new_anchors.items())), indent=0))
        if manifest and not errors:
            write_text(cd / "baseline.json", json.dumps(slim_baseline(manifest), separators=(",", ":")))

    # ------------------------------------------------------------------ report
    print(f"Checked {len(pages)} pages in {rel(docs)}/")
    for title, items in (("FIXED", fixes), ("ERRORS", errors), ("WARNINGS", warnings), ("COVERAGE", coverage)):
        if items:
            print(f"\n{title} ({len(items)})")
            for i in items[:200]:
                print(f"  - {i}")
    if not a.check_only:
        print(f"\nUpdated indexes/stamps in {len(wrote)} pages; wrote .codedocs/pages.json"
              + ("; saved baseline.json" if manifest and not errors else
                 "; baseline NOT saved (fix errors first)" if manifest else "; no manifest - run scan_repo.py"))
    if not errors:
        print("\nOK - no broken links or drifted anchors.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # reports use → ⚠️ 📝; Windows pipes default to cp1252
    sys.exit(main())
