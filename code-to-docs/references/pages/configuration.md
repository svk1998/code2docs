# Configuration - `docs/configuration.md`

**Reader:** a developer setting up an environment, or on-call debugging a misbehaving
deployment.
**Question:** What can be configured, what are the defaults, what breaks if it's missing?
**Write it:** when env vars, config files or settings classes exist.
**Skeleton:** `assets/templates/configuration.md`

## Evidence

The scan's "Environment variables" (each with the reading location and parsed default),
`.env.example` files, config files (`application.yml`, `settings.py`, `appsettings.json`),
settings classes, Dockerfile/compose/k8s env blocks, and the code that *uses* each value.

## Sections

1. **How configuration is loaded:** sources and precedence (env > file > defaults),
   where it's read (link the loader), when (startup vs per request), and profiles/environments.
2. **Settings table per component** (API, worker, frontend…): name, required?, default,
   what it controls, where read (link). Read the use site to describe the effect: "Tickets
   below this confidence go to FALLBACK_TEAM", not "The confidence threshold".
3. **Secrets:** which settings are secrets and how they're provided (names only, never
   values).
4. **Feature flags:** if any, what they toggle.
5. **Examples:** a minimal local `.env` built from the example file.

## Do / don't

- Do flag mismatches with ⚠️: a variable read in code but absent from `.env.example`, or a
  default in code that differs from the example or compose file.
- Do mark required vars: e.g. `os.environ["X"]` (raises if missing) vs `os.getenv("X", default)`.
- Don't copy real secret values from any file.
- Every env var the scan found must appear here; `finalize_docs.py` checks this.
