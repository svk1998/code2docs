# Feature pages - `docs/features/<feature>.md` + `docs/features/README.md`

**Reader:** a developer about to change or debug a feature.
**Question:** How does this work end to end, which files are involved, and where do I
make a change?
**Write it:** one page per feature in the plan. File name: kebab-case of the feature name
(`automatic-routing.md`).
**Skeleton:** `assets/templates/feature.md`; folder index: `assets/templates/features-index.md`

## Evidence

Your trace from Phase 3: read every file on the path, plus the tests for those files.
Config read along the path, tables touched, external calls.

## Sections

1. **Title + summary:** what the feature does from the user's point of view, in 1-3
   sentences, and who triggers it (user via UI, API client, scheduler, event).
2. **How it works:** a `sequenceDiagram` (or `flowchart` for branching logic) of the main
   path, then numbered steps, each naming the symbol with a line link. This is the heart of
   the page.
3. **Files involved:** table: file → role *in this feature* (not a generic description of
   the file). Order by the flow.
4. **Key logic and rules:** thresholds, branches, fallbacks, validation, error handling,
   idempotency, ordering, concurrency. This is what readers can't easily see; be specific
   and link each rule.
5. **Data:** tables/collections read and written, messages published/consumed, with links
   to `data-model.md`.
6. **Configuration:** settings that change this feature's behaviour, linked to
   `configuration.md#…`.
7. **Where to change things:** 2-5 bullets for likely changes: "To change the fallback team
   → `FALLBACK_TEAM` env var", "To add a routing rule → `TicketService.create_ticket`".
8. **Tests:** which tests cover it and what they assert; note important untested paths.
9. **Related:** links to other features, API section, how-tos.

## Folder index (`features/README.md`)

A one-paragraph intro plus the `codedocs:index` block (filled by the finalize script). Add
a short "Feature map" table: feature → trigger → main files, if more than 5 features.

## Do / don't

- Do describe failure paths: what the user/caller sees when each step fails.
- Do keep each step tied to a symbol link, so the page stays verifiable.
- Don't document every helper the flow touches; stop at meaningful steps.
- Don't repeat the API reference; link to the endpoint in `api.md`.
