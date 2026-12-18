# Landing page - `docs/README.md`

**Reader:** anyone opening the docs folder, from a new joiner to a manager.
**Question:** What is this, what can it do, and where do I go next?
**Write it:** always, and last, so it reflects the pages that exist.
**Skeleton:** `assets/templates/landing.md`

## Evidence

The pages you just wrote, the repo README, `summary.md` stats and languages, the
architecture diagram.

## Sections

1. **Title + one paragraph:** what the system does, for whom, and why it exists. Concrete:
   "Routes incoming support tickets to the right team using a text classifier", not
   "A powerful ticket platform".
2. **At a glance:** a small table: main language(s)/frameworks, how it runs (service,
   CLI, library, app), main dependencies (DB, broker, external APIs), where the entry
   points are.
3. **How it fits together:** a copy or simplified version of the architecture diagram
   (≤ 8 nodes) plus 2-3 sentences.
4. **Features:** one line per feature linking to its page.
5. **Start here:** 3-4 reading paths by goal: "Run it locally → getting-started",
   "Understand the design → architecture", "Change something → how-to / code map",
   "Call the API → api".
6. **All pages:** the `codedocs:toc` block. Leave the markers; `finalize_docs.py` fills it.
7. **Open questions:** the `codedocs:gaps` block. `finalize_docs.py` fills it with every
   📝 and ⚠️ note from the other pages, so don't write counts by hand (they go stale).

## Do / don't

- Do keep it to one screen of reading before the table of contents.
- Do link existing human docs (ADRs, runbooks, the root README) under "Other docs".
- Don't repeat the feature pages' content; link to them.
