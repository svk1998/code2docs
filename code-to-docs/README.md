# code-to-docs skill

An agent skill that turns a codebase into reader-focused Markdown docs in `docs/`, made
to render on GitHub Enterprise. It produces:

- an overview
- getting started
- architecture
- feature walkthroughs with flow diagrams
- API reference
- configuration
- data model
- how-to recipes
- code map
- glossary

Every claim links to the source line it came from.

Works with any agent that supports `SKILL.md` skills: Claude Code, Codex and Cline. The
agent writes the docs; the bundled Python scripts do the mechanical parts (scanning,
link checking, change detection).

## Install

Copy the whole `code-to-docs/` folder (keep the folder name; Cline requires it to match
the skill name):

| Agent | Per repository | For your user |
|---|---|---|
| Claude Code | `.claude/skills/code-to-docs/` | `~/.claude/skills/code-to-docs/` |
| Codex | `.agents/skills/code-to-docs/` | `~/.codex/skills/code-to-docs/` |
| Cline | `.cline/skills/code-to-docs/` | `~/.cline/skills/code-to-docs/` |

Restart the agent or start a new session so it picks the skill up.

## Requirements

- Python 3.9+ on the machine where the agent runs. The scripts use only the standard library.
- Git (optional, recommended): used to respect `.gitignore`, stamp commits and list changes.
- Optional: `pip install tree-sitter-language-pack` for more accurate outlines of non-Python
  code. Without it the scripts fall back to pattern matching.

### Air-gapped machines

Everything works offline. If you want tree-sitter there, note that the package downloads
language grammars on first use. Warm its cache on a connected machine by scanning any repo
with the languages you need, then copy `~/.cache/tree-sitter-language-pack/` across. Set
`CODEDOCS_NO_TREESITTER=1` to force the fallback.

## Use

Ask in plain words, for example:

- "Document this repo"
- "Write onboarding docs for the payments service in `services/payments`"
- "Our docs are stale, update them for the latest changes"

The agent will:

1. Scan the repo.
2. Plan the features and pages. It shows you the plan first for large repos.
3. Write the pages.
4. Run the checker.
5. Report open questions that only your team can answer.

Commit both `docs/` and `.codedocs/`. The `.codedocs/` folder holds the baseline that
makes later updates incremental: only pages affected by code changes get rewritten. Its
own `.gitignore` keeps the large scan output (`manifest.json`, `summary.md`) out of git.

## What's inside

```
code-to-docs/
├── SKILL.md                    workflow the agent follows
├── scripts/
│   ├── scan_repo.py            facts about the repo → .codedocs/manifest.json + summary.md
│   ├── finalize_docs.py        link/line checks with auto-fix, Mermaid lint, coverage,
│   │                           table of contents, open-questions list, commit stamps
│   └── detect_changes.py       which pages are stale after code changes
├── references/                 guidance the agent reads when needed
│   ├── feature-discovery.md
│   ├── stack-hints.md          FastAPI, Django, Spring, Android, Express/Nest/Next,
│   │                           React, Go, Rust, C/C++, .NET
│   ├── writing-style.md
│   └── pages/                  one guide per page type
└── assets/templates/           page skeletons and the plan template
```

You can also run the scripts yourself:

```bash
python3 scripts/scan_repo.py /path/to/repo          # then read .codedocs/summary.md
python3 scripts/finalize_docs.py /path/to/repo --check-only
python3 scripts/detect_changes.py /path/to/repo
```

## Page ownership

Generated pages start with `<!-- codedocs:generated -->`. Delete that line from a page
to take it over by hand: the agent will then never rewrite it and will only tell you when
it looks stale.
