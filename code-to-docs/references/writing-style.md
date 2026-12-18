# Writing style

How generated pages should read and render on GitHub Enterprise. Read once before
writing the first page.

## Voice

- Present tense, plain words, short paragraphs (2-4 sentences). "The worker escalates
  stale tickets every 15 minutes", not "This module is responsible for the handling of…".
- Lead each page and section with the answer, then the detail.
- Second person in how-tos and getting started ("Run `make test`").
- No marketing ("robust", "seamless", "powerful"), no filler intros ("In this section we
  will…"), no restating a symbol name as its description.
- Write for a capable developer who is new to *this* codebase: explain domain terms and
  project conventions, not what a REST API or a foreign key is.

## Explaining code well

For anything non-trivial, cover what a reader can't get from the signature:

- **Why it exists** - the problem it solves or the caller that needs it.
- **What triggers it** - request, schedule, event, startup.
- **Behaviour at the edges** - errors, retries, fallbacks, limits, timeouts, defaults.
- **What depends on it** - what breaks or changes if you modify it.

Prefer one real example over three sentences. Take examples from the code or tests, keep
them under ~15 lines, and link the source next to them. Never invent an API call the code
doesn't support.

## Links

GitHub Enterprise resolves relative links inside the repo, so use them everywhere:

| Linking to | Form | Example (from `docs/features/x.md`) |
|---|---|---|
| A symbol | ``[`name`](path#L<line>)`` | ``[`predict`](../../src/classifier/model.py#L24)`` |
| A range | `path#L<start>-L<end>` | `../../src/db/repo.py#L8-L13` |
| A file | ``[`file.py`](path)`` | ``[`repo.py`](../../src/db/repo.py)`` |
| A folder | `[folder/](path/)` | `[src/db/](../../src/db/)` |
| Another page | `[Title](page.md)` / `page.md#heading` | `[Configuration](../configuration.md#model)` |

- Put the symbol name in backticks as the whole link text, optionally with `()` or a
  `Class.method` prefix. `finalize_docs.py` uses this to verify the line and to repair the
  anchor when code moves. Other link texts are fine but get no drift protection.
- Use line numbers from the scan outline or from reading the file; don't guess.
- Never use absolute URLs to the same repo; they break on forks and branches.
- Link the first mention of a symbol in a section, not every mention.

## Gap markers

Use these exact forms so they're easy to search for and count in the final report:

```markdown
> ⚠️ **Unclear:** `predict` returns confidence < 0.5 for most short texts; it is not clear
> whether the fallback team is intended for these.

> 📝 **Needs input:** Why tickets escalate after 24 hours (SLA? team agreement?).
```

⚠️ = ambiguous or surprising behaviour you verified but can't explain.
📝 = a fact only a human has (rationale, ownership, SLAs, deployment targets).

`finalize_docs.py` collects every note into the landing page's "Open questions" list,
using the first sentence. Make that sentence stand on its own.

## Mermaid on GitHub

GitHub renders fenced `mermaid` blocks natively, but its parser is strict:

- Start with a diagram type: `flowchart LR`, `flowchart TD`, `sequenceDiagram`,
  `erDiagram`, `stateDiagram-v2`, `classDiagram`.
- Use simple alphanumeric node ids and quote every label: `svc["TicketService"]`. Labels
  with `()`, `:`, `/`, `{}` or `#` **must** be quoted, e.g. `api["POST /tickets"]`.
- Never use `end` as a node id (it closes subgraphs). Quote subgraph titles:
  `subgraph core["Core"]`.
- In `sequenceDiagram`, participant aliases keep lines short:
  `participant R as routes.py`. Messages can't contain `;` or `#`.
- Keep diagrams small: ≤ 12 nodes or ≤ 10 messages. Split a bigger flow, or show the main
  path and describe branches in text.
- No styling, colours or HTML in labels; it renders inconsistently between GHE versions.

Diagram choice:

| Showing | Use |
|---|---|
| Components and dependencies | `flowchart LR` |
| A request or job flowing through code | `sequenceDiagram` |
| Tables and relations | `erDiagram` |
| Ticket/order/job lifecycle | `stateDiagram-v2` |

## Formatting

- One `# Title` per page, sentence-case headings, no numbering in headings.
- Tables for lists of things with 2+ attributes (files and roles, env vars, endpoints).
  Bullets for steps and short lists. Keep tables ≤ 5 columns so they fit on screen.
- Fenced code blocks with a language (`bash`, `python`, `json`, `http`).
- End feature and concept pages with a short **Related** list of links to sibling pages.
- Keep the `<!-- codedocs:generated -->` marker as the first line and leave the
  `codedocs:toc`, `codedocs:index`, `codedocs:gaps` and `codedocs:footer` markers alone;
  the finalize script owns those blocks.

## Length

Aim for the shortest page that answers its reader's questions. Typical sizes: landing
60-120 lines, feature page 60-150, architecture 80-180, code map scales with the repo.
If a page passes ~250 lines, split it (e.g. `api.md` → `api/README.md` + one page per
resource).
