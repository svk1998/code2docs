# Data model - `docs/data-model.md`

**Reader:** a developer writing queries, migrations or features that touch stored data.
**Question:** What is stored, how is it related, who reads and writes it, and how does it
change over time?
**Write it:** when schema/migration files, ORM models or central domain types exist.
**Skeleton:** `assets/templates/data-model.md`

## Evidence

Schema and migration files (latest state = all migrations applied in order), ORM models,
repository/DAO code (actual queries), domain types/DTOs, enums and status constants.

## Sections

1. **Overview:** storage technologies and what each holds.
2. **ER diagram:** `erDiagram` of main entities and relations (≤ 10 entities; split by
   domain if larger).
3. **One section per entity/table:** purpose, columns table (name, type, constraints,
   meaning), indexes and why they exist (infer from queries that use them), and which code
   reads/writes it (link repo methods, and the features).
4. **Lifecycle / states:** `stateDiagram-v2` for entities with a status field, with which
   code moves each transition.
5. **Migrations:** where they live, how to create and apply one, naming convention.
6. **Key domain types:** important in-memory types (e.g. `Prediction`) that aren't tables.

## Do / don't

- Do note writers from multiple places (e.g. Python service and Go worker both update
  `tickets`): this is crucial context for safe changes.
- Do flag columns that exist but are never read or written (⚠️).
- Don't dump full DDL; link the migration files.
