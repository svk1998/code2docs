<!-- codedocs:generated -->
# Architecture

ticket-router is a small layered Python service with a Go sidecar worker and a minimal
web front end. The three programs don't call each other (apart from the web form calling
the API). They share a single PostgreSQL `tickets` table, which acts as the integration point.

## Components

```mermaid
flowchart LR
  web["Web form (React)"] -->|"POST /tickets"| api["API (FastAPI)"]
  client["API clients"] --> api
  api --> svc["TicketService"]
  svc --> clf["TicketClassifier (TorchScript)"]
  svc --> repo["TicketRepo"]
  repo --> db[("PostgreSQL: tickets")]
  worker["Escalation worker (Go)"] --> db
  clf --> model[/"model file (MODEL_PATH)"/]
```

| Component | Responsibility | Code |
|---|---|---|
| API | HTTP endpoints, request validation, 404s | [`src/api/`](../src/api/) |
| TicketService | Routing decision (model + confidence fallback), reassignment | [`src/core/`](../src/core/) |
| TicketClassifier | Text cleanup and model inference | [`src/classifier/`](../src/classifier/) |
| TicketRepo | All SQL the API runs | [`src/db/`](../src/db/) |
| Escalation worker | Timed SQL update of stale tickets | [`worker/`](../worker/) |
| Web form | Submit a ticket from the browser | [`web/src/`](../web/src/) |

## Main flow: submitting a ticket

```mermaid
sequenceDiagram
  participant C as Client
  participant A as routes.py
  participant S as TicketService
  participant M as TicketClassifier
  participant D as TicketRepo
  C->>A: POST /tickets
  A->>S: create_ticket
  S->>M: predict
  S->>D: insert
  A-->>C: id, team, confidence
```

The service asks the model for a team, replaces it with the fallback team when the model
isn't confident enough, and stores the ticket. Details are in
[Submit and auto-route a ticket](features/submit-and-route.md).

## Layers and boundaries

The Python code is layered `api → core → classifier / db`. Routes never touch the database
or the model directly, and the service gets its collaborators through its constructor.
That's what lets [`tests/test_service.py`](../tests/test_service.py) swap in fakes.

Wiring happens in [`startup`](../src/main.py#L15). It builds the classifier, repository and
service, and assigns the service to a module-level variable in `routes.py`
(`routes.service`) rather than using FastAPI dependency injection. Before startup completes,
`routes.service` is `None`.

## Tech stack

| Concern | Technology | Configured in |
|---|---|---|
| HTTP API | FastAPI + Uvicorn | [`requirements.txt`](../requirements.txt), [`Dockerfile`](../Dockerfile) |
| Model inference | PyTorch (TorchScript model) | `MODEL_PATH` |
| Database | PostgreSQL via psycopg 3 (API) and `database/sql` (worker) | `DATABASE_URL` |
| Worker | Go 1.22, standard library only | [`worker/go.mod`](../worker/go.mod) |
| Web | React 18 + Vite + TypeScript | [`web/package.json`](../web/package.json) |
| CI | GitHub Actions, Python tests only | [`ci.yml`](../.github/workflows/ci.yml) |

## Cross-cutting concerns

- **Configuration:** environment variables only, read once at startup by each program. See
  [Configuration](configuration.md).
- **Database connections:** the API opens one psycopg connection in autocommit mode
  ([`TicketRepo`](../src/db/repo.py#L4)) and shares it across requests. There's no pool and
  no reconnect logic.
- **Error handling:** no custom handlers. FastAPI returns `422` for invalid bodies and `500`
  for unhandled exceptions. The worker logs errors and keeps looping.
- **Concurrency:** FastAPI runs the synchronous endpoints in a thread pool, so the shared
  classifier and the single DB connection are used from several threads.
- **Auth, CORS, logging:** none in the API.

> ⚠️ **Unclear:** the web form calls the API from a different origin
> (`http://localhost:8000` by default), but the API has no CORS middleware. Browsers would
> block these requests unless a proxy or a same-origin deployment is used.

## Deployment and runtime

Only the API has a container image ([`Dockerfile`](../Dockerfile)). It runs
`uvicorn src.main:app` on port 8000. The worker and web app have no deployment files in
this repo.

> 📝 **Needs input:** how the worker and web app are deployed, and how the model file gets
> to `MODEL_PATH` in production.

## Design decisions

- **The database is the integration point between Python and Go.** The two programs stay
  independent, but the `tickets` schema becomes a contract both must follow. Any column
  change needs coordinated edits in [`repo.py`](../src/db/repo.py) and
  [`escalate.go`](../worker/escalate.go).
  > 📝 **Needs input:** why the escalation lives in a separate Go process rather than a
  > scheduled job in the API.
- **Model output is index-based.** Team names live in
  [`TEAMS`](../src/classifier/labels.py#L1), whose order must match the model's training.
  See [Add a team](how-to/add-a-team.md).
- **Confidence fallback instead of rejecting.** Low-confidence tickets are still stored,
  but in a catch-all team, so no ticket is lost.

## Related

- [Code map](code-map.md)
- [Data model](data-model.md)
- [Features](features/README.md)

<!-- codedocs:footer:start -->

---
<sub>Generated by code-to-docs from `fce5273` on 2026-12-18. Remove the <code>codedocs:generated</code> marker at the top to stop regeneration of this page.</sub>
<!-- codedocs:footer:end -->
