# Docs plan: ticket-router

Scanned at commit `7606d72`. Audience: developers joining the team.
Scope: whole repo (Python API, Go worker, React web form).

## Features

### Submit and auto-route a ticket → `docs/features/submit-and-route.md`
- Entry: POST /tickets → src/api/routes.py#L20 (create_ticket); web form web/src/TicketForm.tsx → submitTicket
- Path: routes.create_ticket → TicketService.create_ticket → TicketClassifier.predict → TicketRepo.insert
- Files: web/src/TicketForm.tsx, web/src/api.ts, src/api/routes.py, src/core/service.py, src/classifier/model.py, src/classifier/labels.py, src/db/repo.py
- Key logic: confidence < CONFIDENCE_THRESHOLD → FALLBACK_TEAM; text lowercased, whitespace-collapsed, cut to 2000 chars
- Data: tickets (insert)
- Questions: why 0.5 default threshold? (📝)

### View and reassign tickets → `docs/features/view-and-reassign.md`
- Entry: GET /tickets/{ticket_id} (L26), POST /tickets/{ticket_id}/reassign (L34)
- Path: routes → TicketService.get / reassign → TicketRepo.get / update_team
- Key logic: GET 404s when missing; reassign has no existence check and no team validation (⚠️)
- Data: tickets (select, update team + updated_at)

### Stale ticket escalation → `docs/features/stale-escalation.md`
- Entry: worker/main.go#L11 main loop
- Path: main → EscalateStale (SQL UPDATE)
- Key logic: open + untouched for STALE_HOURS → team 'escalations'; runs every ESCALATE_INTERVAL; parse errors ignored (⚠️)
- Data: tickets (update)
- Questions: SLA behind 24h (📝); no postgres driver import (⚠️)

## Pages

- [x] docs/code-map.md
- [x] docs/features/README.md
- [x] docs/features/submit-and-route.md
- [x] docs/features/view-and-reassign.md
- [x] docs/features/stale-escalation.md
- [x] docs/architecture.md
- [x] docs/api.md
- [x] docs/configuration.md
- [x] docs/data-model.md
- [x] docs/getting-started.md
- [x] docs/how-to/README.md
- [x] docs/how-to/add-an-endpoint.md
- [x] docs/how-to/add-a-team.md
- [x] docs/glossary.md
- [x] docs/README.md
- [x] finalize_docs.py --fix passes

Skipped pages and why: none.

## Open questions (📝 for the final report)

- Why the 0.5 default confidence threshold?
- What SLA does the 24-hour escalation window represent?
- How are the API, worker and web app deployed (only the API has a Dockerfile)?
- How is the model file trained and versioned?
