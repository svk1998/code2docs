# code2docs

An agent skill that turns a codebase into documentation developers actually want to
read, with every claim linked to the source line it came from. The pages are Markdown in
`docs/` and render on GitHub and GitHub Enterprise.

It works with any agent that supports `SKILL.md` skills: **Claude Code**, **Codex** and
**Cline**. The agent reads the code and writes the docs, while bundled Python scripts
handle the mechanical parts: scanning, link checking and change detection.

## What you get

```
docs/
  README.md            overview, architecture diagram, open questions, table of contents
  getting-started.md   prerequisites, setup, run, test
  architecture.md      components, data flow, tech stack, design decisions
  features/*.md        how each feature works end to end, and where to change it
  api.md               endpoints / CLI / public API with examples
  configuration.md     every env var and setting, its default and effect
  data-model.md        tables, relations, lifecycle
  how-to/*.md          recipes such as "add an endpoint", based on real examples
  code-map.md          folder map, key files and their roles
  glossary.md          domain terms
```

Pages are only written when the code supports them: a repo without a database gets no
data-model page.

What sets it apart from a per-file doc generator:

- **Organized by feature, not by file.** Each feature page traces a flow from the entry
  point through the logic to the data, with a sequence diagram.
- **Verifiable.** Every claim links to `file#Lline`. The checker confirms each link still
  points at the right code, and fixes links whose code moved.
- **Honest about gaps.** `⚠️ Unclear` marks behaviour that looks unintended. `📝 Needs
  input` marks things only your team knows. Both are collected into an open-questions list
  on the landing page.
- **Incremental updates.** After code changes, only the affected pages are revisited.

See [`examples/ticket-router`](examples/ticket-router/docs/README.md) for a complete
generated example on a small Python, Go and TypeScript repo. Its baseline records a commit
from the repo it was generated in, which isn't in this repository's history. To try update
mode on it, copy the folder into a git repo of its own, commit, and run `scan_repo.py` and
`finalize_docs.py --fix` once to set a fresh baseline.

## Install

Copy the [`code-to-docs/`](code-to-docs/) folder into your agent's skills directory. Keep
the folder name: Cline requires it to match the skill name.

| Agent | Per repository | For your user |
|---|---|---|
| Claude Code | `.claude/skills/code-to-docs/` | `~/.claude/skills/code-to-docs/` |
| Codex | `.agents/skills/code-to-docs/` | `~/.codex/skills/code-to-docs/` |
| Cline | `.cline/skills/code-to-docs/` | `~/.cline/skills/code-to-docs/` |

```bash
git clone https://github.com/svk1998/code2docs
cp -r code2docs/code-to-docs ~/.claude/skills/      # or your agent's folder
```

Start a new agent session so the skill is picked up.

**Requirements:** Python 3.9+ (standard library only) and git (recommended). Optionally,
`pip install tree-sitter-language-pack` gives more accurate outlines of non-Python code.
Everything works offline; see [`code-to-docs/README.md`](code-to-docs/README.md) for
air-gapped setup.

## Use

Ask your agent in plain words:

- "Document this repo"
- "Write onboarding docs for `services/payments`"
- "Our docs are stale, update them for the latest changes"

The agent then:

1. Scans the repo.
2. Plans the features and pages (and shows you the plan first on large repos).
3. Writes the pages.
4. Runs the checker.
5. Reports the open questions.

Commit `docs/` and `.codedocs/` afterwards. `.codedocs/` holds the small baseline that
makes the next update incremental.

## Repository layout

```
code-to-docs/        the skill: SKILL.md, scripts/, references/, assets/templates/
examples/
  ticket-router/     sample repo with its generated docs/ and .codedocs/
```
