# How-to recipes - `docs/how-to/<recipe>.md` + `docs/how-to/README.md`

**Reader:** a developer with a concrete change to make.
**Question:** What are the exact steps to do X the way this codebase does it?
**Write it:** for 2-5 changes that recur and follow a visible pattern: adding an endpoint,
a CLI command, a migration, a new label/enum value, a new integration, a config flag.
File name: imperative kebab-case (`add-an-endpoint.md`).
**Skeleton:** `assets/templates/how-to.md`; folder index: `assets/templates/how-to-index.md`

## Evidence

An existing instance of the pattern (the most recent or cleanest one) and every place it
touches: route registration, service, repository, migration, tests, config, docs. Check
git history for commits that added a similar thing; they show the full set of touched files.

## Sections

1. **Title + when to use it.**
2. **Steps:** numbered; each names the file to change, what to add, and a short snippet
   modelled on the existing instance (link it as "see `X` for a complete example").
3. **Checklist:** things easy to forget (register the router, add the env var to
   `.env.example`, update the Go worker too, add a test).
4. **Verify:** how to confirm it works (test to run, request to send).

## Do / don't

- Do base every recipe on a real existing example and say which one.
- Don't write a recipe for something done once, or for generic framework usage that the
  framework's own docs cover.
