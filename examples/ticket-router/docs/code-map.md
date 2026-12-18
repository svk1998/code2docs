<!-- codedocs:generated -->
# Code map

Where things live and what the important files do. The repo has three programs that share
one PostgreSQL database: a Python API, a Go background worker and a small React form.

## Folder map

```text
ticket-router/
├── src/                Python API (FastAPI): routes, service, classifier, database access
│   ├── api/            HTTP endpoints and request models
│   ├── core/           Business logic: routing decision, reassignment
│   ├── classifier/     ML model wrapper and the list of teams
│   └── db/             SQL queries against the tickets table
├── worker/             Go worker that escalates stale tickets
├── web/                React + Vite ticket form and API client
├── migrations/         SQL schema
├── tests/              pytest unit tests for the Python service
├── Dockerfile          Container image for the API only
└── Makefile            run / test / migrate shortcuts
```

| Folder | Purpose | Main files |
|---|---|---|
| [`src/api/`](../src/api/) | HTTP layer: validates requests, calls the service | `routes.py` |
| [`src/core/`](../src/core/) | Decides the team and coordinates classifier + database | `service.py` |
| [`src/classifier/`](../src/classifier/) | Loads the TorchScript model and turns scores into a team | `model.py`, `labels.py` |
| [`src/db/`](../src/db/) | All SQL used by the API | `repo.py` |
| [`worker/`](../worker/) | Separate Go process, runs forever | `main.go`, `escalate.go` |
| [`web/src/`](../web/src/) | Browser form that submits tickets | `TicketForm.tsx`, `api.ts` |
| [`migrations/`](../migrations/) | Table and index definitions | `001_init.sql` |

## Key files

| File | Role | Main symbols | Used by features |
|---|---|---|---|
| [`src/api/routes.py`](../src/api/routes.py) | The only HTTP surface: four ticket endpoints under `/tickets` | [`create_ticket`](../src/api/routes.py#L21), [`get_ticket`](../src/api/routes.py#L27), [`reassign`](../src/api/routes.py#L35), [`close_ticket`](../src/api/routes.py#L41) | [Submit](features/submit-and-route.md), [View and reassign](features/view-and-reassign.md) |
| [`src/core/service.py`](../src/core/service.py) | Orchestrates ticket creation: classify → apply confidence fallback → persist | [`TicketService.create_ticket`](../src/core/service.py#L12) | [Submit](features/submit-and-route.md), [View and reassign](features/view-and-reassign.md) |
| [`src/classifier/model.py`](../src/classifier/model.py) | Loads the model once and returns the most likely team with its confidence | [`TicketClassifier.predict`](../src/classifier/model.py#L24), [`Prediction`](../src/classifier/model.py#L9) | [Submit](features/submit-and-route.md) |
| [`src/db/repo.py`](../src/db/repo.py) | Every query the API runs against `tickets` | [`TicketRepo.insert`](../src/db/repo.py#L8), [`TicketRepo.update_team`](../src/db/repo.py#L21) | all API features |
| [`src/main.py`](../src/main.py) | App entry point: creates the FastAPI app and wires the service at startup | [`startup`](../src/main.py#L15) | all API features |
| [`src/config.py`](../src/config.py) | Reads the API's environment variables into a frozen `Settings` object | [`load_settings`](../src/config.py#L15) | all API features |
| [`worker/main.go`](../worker/main.go) | Worker entry point: reads settings, loops forever calling the escalation | [`main`](../worker/main.go#L11) | [Escalation](features/stale-escalation.md) |
| [`worker/escalate.go`](../worker/escalate.go) | The escalation SQL and the DB connection helper | [`EscalateStale`](../worker/escalate.go#L6) | [Escalation](features/stale-escalation.md) |
| [`web/src/api.ts`](../web/src/api.ts) | Browser-side client for the ticket API | [`submitTicket`](../web/src/api.ts#L5) | [Submit](features/submit-and-route.md) |
| [`web/src/TicketForm.tsx`](../web/src/TicketForm.tsx) | Subject + body form that shows the routed team | [`TicketForm`](../web/src/TicketForm.tsx#L4) | [Submit](features/submit-and-route.md) |

## Other files

- **[`src/classifier/`](../src/classifier/)** — [`labels.py`](../src/classifier/labels.py) holds
  `TEAMS`, the ordered team list that maps model output indexes to team names.
- **Package markers** — `src/__init__.py`, `src/api/__init__.py`, `src/core/__init__.py`,
  `src/classifier/__init__.py`, `src/db/__init__.py` are empty.
- **[`migrations/001_init.sql`](../migrations/001_init.sql)** — creates `tickets` and its
  team/status index. See [Data model](data-model.md).
- **Build files** — [`Dockerfile`](../Dockerfile) (API image), [`Makefile`](../Makefile),
  [`requirements.txt`](../requirements.txt), [`web/package.json`](../web/package.json),
  [`worker/go.mod`](../worker/go.mod), [CI workflow](../.github/workflows/ci.yml).

## Tests

[`tests/test_service.py`](../tests/test_service.py) unit-tests `TicketService` with fake
classifier and repository objects. It covers the low-confidence fallback only. There are no
tests for the routes, the repository SQL, the Go worker or the web form.

> ⚠️ **Unclear:** [`TicketRepo.stale_open`](../src/db/repo.py#L24) is never called. The Go
> worker runs its own escalation query instead.

## Generated and vendored code

None.

## Related

- [Architecture](architecture.md)
- [Features](features/README.md)

<!-- codedocs:footer:start -->

---
<sub>Generated by code-to-docs from `fce5273` on 2026-12-18. Remove the <code>codedocs:generated</code> marker at the top to stop regeneration of this page.</sub>
<!-- codedocs:footer:end -->
