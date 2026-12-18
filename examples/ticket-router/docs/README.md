<!-- codedocs:generated -->
# ticket-router

ticket-router routes incoming support tickets to the right team. A machine-learning
classifier reads each ticket and picks a team, with a fallback team when it isn't sure. A
background worker escalates tickets nobody has touched for a day. It's built for the
support teams that own the queues, and for the developers who maintain the routing.

## At a glance

| | |
|---|---|
| **Type** | HTTP API + background worker + small web form |
| **Stack** | Python 3.11 / FastAPI / PyTorch · Go 1.22 · React 18 + Vite |
| **Depends on** | PostgreSQL (`tickets` table), a TorchScript model file |
| **Runs as** | `uvicorn src.main:app` (port 8000), `go run ./worker`, `npm run dev` in `web/` |

## How it fits together

```mermaid
flowchart LR
  web["Web form"] --> api["Python API"]
  client["API clients"] --> api
  api --> model["Classifier model"]
  api --> db[("PostgreSQL")]
  worker["Go escalation worker"] --> db
```

The API classifies and stores tickets. The Go worker updates the same table on a timer.
The table is the only link between the two programs. See [Architecture](architecture.md).

## Features

- [Submit and auto-route a ticket](features/submit-and-route.md) — the classifier picks a
  team, or the fallback team below the confidence threshold.
- [View, reassign and close tickets](features/view-and-reassign.md) — fetch a ticket,
  correct its team, close it.
- [Stale ticket escalation](features/stale-escalation.md) — untouched open tickets move to
  `escalations`.

## Start here

- **Run it locally** → [Getting started](getting-started.md)
- **Understand the design** → [Architecture](architecture.md)
- **Find where code lives** → [Code map](code-map.md)
- **Make a change** → [How-to guides](how-to/README.md)
- **Call the API** → [API](api.md)

## Open questions

Notes left in these docs where the code alone couldn't answer. This list is generated from
the pages, so it stays current.

<!-- codedocs:gaps:start -->
**📝 Needs input (6)** — only the team can answer these:

- [Architecture](architecture.md): how the worker and web app are deployed, and how the model file gets to `MODEL_PATH` in production.
- [Architecture](architecture.md): why the escalation lives in a separate Go process rather than a scheduled job in the API.
- [Stale ticket escalation](features/stale-escalation.md): what the 24-hour window represents (an SLA?), and who works the `escalations` queue.
- [Submit and auto-route a ticket](features/submit-and-route.md): why the default threshold is `0.5`, and whether it was tuned on real data.
- [Getting started](getting-started.md): where to get the model file for local development.
- [Add a team](how-to/add-a-team.md): where the training pipeline lives and how models are versioned.

**⚠️ Unclear behaviour (13)** — verified in code, possibly unintended:

- [API](api.md): a non-existent `ticket_id` still returns `200`.
- [Architecture](architecture.md): the web form calls the API from a different origin (`http://localhost:8000` by default), but the API has no CORS middleware.
- [Code map](code-map.md): `TicketRepo.stale_open` is never called.
- [Configuration](configuration.md): `MAX_TEXT_CHARS` is loaded into `Settings` but nothing uses it yet.
- [Configuration](configuration.md): invalid `STALE_HOURS` or `ESCALATE_INTERVAL` values aren't rejected; they become `0`.
- [Data model](data-model.md): no query in this repo filters by `team`.
- [Stale ticket escalation](features/stale-escalation.md): bad values are ignored silently.
- [Stale ticket escalation](features/stale-escalation.md): `mustOpen` calls `sql.Open("postgres", …)`, but nothing imports a Postgres driver (such as `github.com/lib/pq`), and `go.mod` has no depende…
- [Submit and auto-route a ticket](features/submit-and-route.md): whether concurrent `predict` calls are actually safe with this TorchScript model, given the "not thread-safe" note in `TicketClassifier`.
- [View, reassign and close tickets](features/view-and-reassign.md): reassign doesn't check that the ticket exists.
- [View, reassign and close tickets](features/view-and-reassign.md): `team` isn't validated against `TEAMS`, so any string is accepted, including typos.
- [Getting started](getting-started.md): the worker has no Postgres driver import, so it will likely log "unknown driver" on every run.
- [Getting started](getting-started.md): the API has no CORS setup, so the browser may block the form's requests to `localhost:8000`.
<!-- codedocs:gaps:end -->

## Other docs

- [Repository README](../README.md)

## All pages

<!-- codedocs:toc:start -->
- [API](api.md) — The API is served by FastAPI on port 8000 (see `Dockerfile`).
- [Architecture](architecture.md) — ticket-router is a small layered Python service with a Go sidecar worker and a minimal web front end.
- [Code map](code-map.md) — Where things live and what the important files do.
- [Configuration](configuration.md) — All three programs are configured only through environment variables, each read once when the program starts.
- [Data model](data-model.md) — Everything lives in one PostgreSQL table, `tickets`.
- [Getting started](getting-started.md) — By the end you'll have the API running against a local PostgreSQL database, and optionally the escalation worker and the web form.
- [Glossary](glossary.md)

**Features**

- [Features](features/README.md) — ticket-router takes in support tickets, picks a team for each using an ML classifier, lets API clients look tickets up, correct the team and close them, and esc…
- [Stale ticket escalation](features/stale-escalation.md) — A separate Go process checks the database on a timer.
- [Submit and auto-route a ticket](features/submit-and-route.md) — A user (through the web form) or any API client submits a ticket with a subject and body.
- [View, reassign and close tickets](features/view-and-reassign.md) — API clients can fetch a ticket by id, move a ticket to a different team when the automatic routing got it wrong, and close a ticket once it's handled.

**How-to guides**

- [How-to guides](how-to/README.md) — Step-by-step recipes for changes that come up often, each based on an existing example in the code.
- [Add a team](how-to/add-a-team.md) — Use this when tickets need a new destination team.
- [Add an endpoint](how-to/add-an-endpoint.md) — Use this when the API needs a new operation on tickets.
<!-- codedocs:toc:end -->

<!-- codedocs:footer:start -->

---
<sub>Generated by code-to-docs from `fce5273` on 2026-12-18. Remove the <code>codedocs:generated</code> marker at the top to stop regeneration of this page.</sub>
<!-- codedocs:footer:end -->
