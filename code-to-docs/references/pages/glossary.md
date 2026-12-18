# Glossary - `docs/glossary.md`

**Reader:** a newcomer meeting domain words or project jargon.
**Question:** What does this term mean here?
**Write it:** when there are at least ~5 domain or project-specific terms (business
concepts, internal names, abbreviations, status values). Skip it for purely technical repos.
**Skeleton:** `assets/templates/glossary.md`

## Evidence

Class and table names, enum values and status strings, constants, comments, README, and
words that recur across feature pages.

## Format

Alphabetical table: term → meaning *in this codebase* → where it appears (link). Include
status values and their meanings, internal acronyms, and names that differ between layers
("team" in the API = "queue" in the worker).

## Do / don't

- Do define terms the way the code uses them, and note conflicting usages (⚠️).
- Don't define general tech terms (REST, ORM, JWT).
