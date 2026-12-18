# Getting started - `docs/getting-started.md`

**Reader:** a developer setting up the project for the first time.
**Question:** How do I get from a fresh clone to running it and running the tests?
**Write it:** when build/run files exist (the scan's "Build / run / CI files").
**Skeleton:** `assets/templates/getting-started.md`

## Evidence

Read these, in this order of trust: CI workflow (it really runs, so it's the most
reliable), Dockerfile / compose, Makefile / package.json scripts / pyproject, `.env.example`,
the root README (may be stale; prefer CI when they disagree and add a ⚠️).

## Sections

1. **Prerequisites:** tools and versions (from CI images, `.nvmrc`, `go.mod`, Dockerfile
   base image, `pyproject` `requires-python`), and services needed (DB, broker: from compose).
2. **Setup:** clone-to-ready commands in a single `bash` block, in order: install deps,
   copy env file, start services, run migrations, seed data if any.
3. **Run:** how to start each process (API, worker, frontend) and how to tell it works
   (URL, port, health endpoint, log line).
4. **Test:** unit/integration commands, what needs to be running for them, how to run one test.
5. **Common tasks:** lint, format, build, generate code; only those that exist.
6. **Troubleshooting:** only problems the code makes likely (e.g. required env var raises
   at startup, model file must exist). Don't invent generic advice.

## Do / don't

- Do copy exact commands from the build files; link the file they came from.
- Do mark untested steps: you usually can't run them, so say "from CI" or "from Makefile"
  rather than implying you verified them.
- Don't list every Makefile target; pick the ones a newcomer needs.
- Don't include secrets or real credentials, even if found in example files.
