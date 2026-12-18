# Architecture - `docs/architecture.md`

**Reader:** a developer or lead who wants the big picture before touching code.
**Question:** What are the parts, how do they talk, and why is it built this way?
**Write it:** always (even a small repo has components and a data flow).
**Skeleton:** `assets/templates/architecture.md`

## Evidence

`summary.md` directory dependencies (`dir → dir` edges), entry points, build/deploy files
(processes, services, ports), the feature traces you made, config (external systems), and
comments/commit messages for rationale.

## Sections

1. **Overview:** 1-2 paragraphs: architectural style (monolith, services, library,
   layered, event-driven) and the main flow of data.
2. **Components:** `flowchart LR` of processes and major modules plus external systems
   (DB, queues, third-party APIs). Then a table: component → responsibility → code location.
   Use the scan's directory edges for arrows, but draw *meaningful* components, not every
   folder.
3. **Request / data flow:** a `sequenceDiagram` of the single most important flow (usually
   the core feature) with a short narrative. Link to the feature page for detail.
4. **Layers and boundaries:** which layer may call which (e.g. api → core → db), and
   whether the code respects it. Note violations as ⚠️ only if you saw them.
5. **Tech stack:** table: concern → technology → where it's configured.
6. **Cross-cutting concerns:** auth, error handling, logging, transactions, concurrency,
   caching: how each is done and where. Only those that exist.
7. **Deployment and runtime:** processes, how they start, scaling notes, from
   Dockerfile/compose/k8s. Keep short.
8. **Design decisions:** decisions visible in the code (e.g. "one shared model instance,
   not thread-safe", "Go worker shares the DB instead of an API"), each with its rationale
   if found in comments/docs/commits, otherwise `📝 Needs input: why?`.

## Do / don't

- Do explain consequences: "Because the worker writes the same table, a schema change must
  update both the Python repo and the Go worker."
- Don't paste the directory tree here; that's the code map's job.
- Don't claim scalability or performance properties you can't see in the code.
