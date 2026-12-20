---
name: code-to-docs
description: Generate reader-focused documentation for a codebase as Markdown in docs/ that renders on GitHub Enterprise - overview, getting started, architecture, feature walkthroughs with flow diagrams, API, configuration, data model, how-to recipes, code map and glossary, with every claim linked to source lines. Use whenever the user wants to document a repo, service, module or monorepo; write onboarding, architecture or developer docs from code; explain how a codebase works in a lasting doc; build a docs folder or wiki from source; or refresh stale docs after code changes. Trigger even if they only say "document this repo", "write docs for this", "explain this codebase for new joiners" or "our docs are out of date". Not for a single docstring, a README badge tweak, or a one-off explanation in chat.
---

# Code to docs

Turn a repository into documentation a developer would actually want to read: what the
system is, how to run it, how each feature works end to end, where to change things, and
what every setting does. Output is plain Markdown in `docs/`, written for GitHub Enterprise
(relative links, native Mermaid, folder `README.md` landing pages).

`SKILL_DIR` below means the folder containing this file. Scripts need Python 3.9+ and only
the standard library; if `tree-sitter-language-pack` is installed they use it for more
accurate outlines of non-Python code, otherwise they fall back to pattern matching.
Commands below use `python3`; on Windows, where `python3` is often a Microsoft Store
stub, use `python` or `py -3` instead.

## Principles

These matter more than any template, because they are what separates useful docs from
generated filler:

1. **Organize by the reader's questions, not the folder tree.** People open docs asking
   "what is this?", "how do I run it?", "how does X work?", "where do I change Y?", "what
   does this setting do?". A page per source file answers none of these well, so feature
   pages and a code map replace per-file pages.
2. **Every claim comes from code you read.** Link it to the source line
   (``[`predict`](../src/model.py#L24)``). If you didn't read it, don't state it. The scan's
   outline is a map for finding code, not a substitute for reading it.
3. **Explain, don't restate.** "`retry()` retries the call" adds nothing. Say why it exists,
   what triggers it, what happens on failure, and what a change would affect.
4. **Be honest about gaps.** Code rarely records *why*. Use `> ⚠️ **Unclear:** …` when
   behaviour is ambiguous and `> 📝 **Needs input:** …` when only a human knows (design
   rationale, SLAs, ownership). A visible gap is fixable; a confident guess misleads.
5. **No evidence, no page.** No database means no `data-model.md`. An empty or padded page
   costs reader trust.
6. **Only write inside `docs/` and `.codedocs/`.** Never edit source code, and never
   overwrite a page that lacks the `<!-- codedocs:generated -->` marker; that page belongs
   to a human.

## Choose the mode

- **Resume:** `.codedocs/plan.md` exists with unchecked items → continue from the first
  unchecked item. Long runs get interrupted (context limits, new session); the plan file is
  how you pick up without redoing work.
- **Update:** `.codedocs/baseline.json` exists → follow [Update mode](#update-mode).
- **Fresh:** otherwise → follow the six phases below.

## Phase 1 - Scope

Defaults: whole repository, output to `docs/`, audience = developers joining the team.
Only ask the user when the answer changes the work and you can't infer it:

- Monorepo with several independent apps → which ones, or all (one section per app)?
- `docs/` already holds human-written docs → keep them and write generated pages alongside,
  linking to the existing ones from the overview. If a page you'd write already exists
  without the `codedocs:generated` marker (often `docs/README.md`), write the whole
  generated set into `docs/code/` instead and pass `--docs-dir docs/code` to every script.
- User named a folder or feature → pass `--scope <dir>` to the scan and keep pages focused.

## Phase 2 - Scan

```bash
python3 SKILL_DIR/scripts/scan_repo.py <repo> [--scope src/payments] [--exclude 'legacy/*']
```

Then read `.codedocs/summary.md` in full. It lists existing docs, build/run/CI files, config
and schema files, entry points (routes, CLIs, mains, jobs, consumers), environment
variables with defaults, files ranked by importance, directory dependencies, tests, and
outlines of the important files with line numbers.

Next read, in this order: the existing README and docs, the build and run files (they
tell you how the project is really started), and the top-ranked files. For detail beyond
the summary, query `.codedocs/manifest.json`, for example:

```bash
python3 -c "import json;m=json.load(open('.codedocs/manifest.json'));print([f['path'] for f in m['files'] if 'auth' in f['path']])"
```

## Phase 3 - Plan

Read `references/feature-discovery.md`, then decide:

- **Features:** group entry points into 3-12 user-visible capabilities and trace each one
  through the code (entry → logic → data/external calls).
- **Pages:** pick from the page set below; skip any page without evidence.
- **How-to recipes:** 2-5 recurring changes that follow a visible pattern in the code
  (e.g. "add an endpoint", "add a new team label").

Write the plan to `.codedocs/plan.md` using `assets/templates/plan.md`. It is your
checklist and your resume point.

If the repo has more than ~50 non-trivial source files or more than 8 features, show the
user the feature list and page list and wait for a go-ahead: renaming or merging features
is cheap now and expensive after the pages exist. For smaller repos, continue and list
the plan in the final report instead.

## Phase 4 - Write

### Page set

| Page | Write it when | Guide |
|---|---|---|
| `docs/README.md` (landing) | always, **last** | `references/pages/landing.md` |
| `docs/getting-started.md` | build/run files exist | `references/pages/getting-started.md` |
| `docs/architecture.md` | always | `references/pages/architecture.md` |
| `docs/features/README.md` + `docs/features/<feature>.md` | entry points exist (or library API areas) | `references/pages/feature.md` |
| `docs/api.md` | HTTP/RPC/GraphQL/CLI surface or a public library API | `references/pages/api.md` |
| `docs/configuration.md` | env vars or config files are read | `references/pages/configuration.md` |
| `docs/data-model.md` | schemas, migrations, ORM models or key domain types | `references/pages/data-model.md` |
| `docs/how-to/README.md` + `docs/how-to/<recipe>.md` | a repeatable change pattern exists | `references/pages/how-to.md` |
| `docs/code-map.md` | always | `references/pages/code-map.md` |
| `docs/glossary.md` | domain terms a newcomer wouldn't know (5+) | `references/pages/glossary.md` |

### Order

1. `code-map.md` - forces you to look at every directory first.
2. Feature pages - the core of the docs; reading the code for these teaches you the system.
3. `architecture.md`, `api.md`, `configuration.md`, `data-model.md` - now grounded in what
   the features showed you.
4. `getting-started.md`, how-to recipes, `glossary.md`.
5. `docs/README.md` last, so it summarizes what the docs really contain.

### For each page

1. Read its guide in `references/pages/` and its skeleton in `assets/templates/`.
2. Read the actual code behind every claim. Follow calls across files; read tests for
   intended behaviour and for real examples.
3. Write the page. Start it with `<!-- codedocs:generated -->`. Follow
   `references/writing-style.md` (read it once before the first page): link symbols as
   ``[`name`](relative/path#L<line>)`` so drifted links can be auto-fixed later, quote
   Mermaid labels, keep diagrams small.
4. Tick the page in `.codedocs/plan.md`.

Link paths are relative to the page: from `docs/architecture.md` a file is
`../src/app.py#L10`; from `docs/features/x.md` it is `../../src/app.py#L10`.

### Large repos

Don't read everything. Start from entry points and follow the calls; summaries of
untouched areas come from outlines and a quick skim. If the agent you're running in
supports subagents, write feature pages in parallel: give each subagent its plan entry,
`references/pages/feature.md`, `references/writing-style.md` and the skeleton, and keep the
cross-cutting pages (architecture, overview, code map) for yourself so they stay
consistent. Otherwise go feature by feature, ticking the plan as you go.

## Phase 5 - Verify

```bash
python3 SKILL_DIR/scripts/finalize_docs.py <repo> --fix
```

It checks:

- every relative link and heading anchor;
- that each code link still lands on the line it was written for. Symbol links are matched
  to the symbol, and every line link is pinned to the text of that line in
  `.codedocs/anchors.json`. `--fix` moves anchors whose code shifted.
- Mermaid syntax that GitHub rejects;
- leftover placeholders;
- coverage gaps: important files, entry points and env vars the docs never mention.

It also regenerates the table of contents, folder page lists and the landing page's
open-questions list, stamps each generated page whose content changed with the commit,
and saves the baseline for future updates.

- **Errors** must be fixed; rerun until it exits cleanly. The baseline is only saved when
  there are no errors.
- **Human-owned pages** (no `codedocs:generated` marker) are never edited by `--fix`. Their
  problems show up as warnings tagged `[human-owned page]`: list them for the user rather
  than fixing them.
- **Warnings and coverage:** decide each one. An undocumented env var usually belongs in
  `configuration.md`; an unlinked important file usually means a feature page missed a
  step. Some gaps are fine (dev tooling); leave those.

Then reread the landing page and one feature page as a newcomer would and ask:

- Could someone run the project from `getting-started.md` alone?
- Does each feature page say where to make a change, not just what exists?
- Is any sentence a restatement of a function name? Cut or replace it.
- Is any claim not traceable to a link or a file you read? Verify it or mark it ⚠️.

## Phase 6 - Report

Tell the user, briefly:

- pages written and the features identified;
- the 📝 **Needs input** items (the landing page's open-questions list has them all),
  since those need a human;
- coverage gaps you chose to leave, and why;
- how to view: commit `docs/` and `.codedocs/` and open `docs/README.md` on GitHub
  Enterprise. `.codedocs/` holds the baseline that makes later updates incremental. Its own
  `.gitignore` keeps the large, regenerated scan files out of git.

Don't commit or push unless the user asks.

## Update mode

For "refresh the docs", "update docs after my changes", or any run where
`.codedocs/baseline.json` exists:

```bash
python3 SKILL_DIR/scripts/scan_repo.py <repo>
python3 SKILL_DIR/scripts/detect_changes.py <repo>
```

`detect_changes.py` lists:

- added, removed and modified files, with symbol-level changes (added, removed,
  signature changed);
- entry point and env var changes, and changed build or schema files;
- **pages likely stale:** they mention a removed or re-signed symbol, or cover a category
  that changed;
- **pages to skim:** they only link a changed file;
- new files that no page covers.

1. For each listed page, read the diff of its sources (`git diff <baseline-commit> -- <file>`)
   and edit only what is no longer true. Skim pages usually need no edit, but check that
   behaviour they describe didn't change (a new status value, a changed default). If the
   report says the baseline commit is not in history (squash merge, rebase), there is no
   diff to read: work from its symbol-level changes and the current code instead.
2. Pages without the `codedocs:generated` marker are human-owned: don't edit them; tell the
   user what looks stale instead.
3. New uncovered files and new entry points: add to an existing feature, create a new
   feature page (and add it to `.codedocs/plan.md`), or list in the code map only.
4. Run `finalize_docs.py --fix` and report what changed and why.

If the change set is huge (most files modified, or a rewrite), regenerate from Phase 3
instead, keeping human-owned pages.

## Reference files

| File | Read when |
|---|---|
| `references/feature-discovery.md` | Phase 3, finding and tracing features |
| `references/stack-hints.md` | the scan misses entry points/config for a framework, or you need to know where a stack keeps things |
| `references/writing-style.md` | once before writing the first page |
| `references/pages/<page>.md` | before writing that page |
| `assets/templates/<page>.md` | skeleton to copy for that page |
| `assets/templates/plan.md` | Phase 3 |
