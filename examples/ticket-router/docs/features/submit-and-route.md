<!-- codedocs:generated -->
# Submit and auto-route a ticket

A user (through the web form) or any API client submits a ticket with a subject and body.
The API asks the classifier which team should own it. If the classifier isn't confident
enough, the ticket goes to a fallback team instead. The ticket is saved, and the caller
gets back its id, the chosen team and the confidence.

## How it works

```mermaid
sequenceDiagram
  participant W as TicketForm.tsx
  participant R as routes.py
  participant S as service.py
  participant M as model.py
  participant D as repo.py
  W->>R: POST /tickets with subject and body
  R->>S: create_ticket(subject, body)
  S->>M: predict(subject + body)
  M-->>S: Prediction(team, confidence)
  S->>S: below threshold? use fallback team
  S->>D: insert(subject, body, team, confidence)
  D-->>S: new id
  S-->>R: id, team, confidence
  R-->>W: JSON response
```

1. **Form submit** — [`TicketForm`](../../web/src/TicketForm.tsx#L4) calls
   [`submitTicket`](../../web/src/api.ts#L5), which POSTs JSON to `${VITE_API_URL}/tickets`
   and throws if the response isn't 2xx.
2. **Validation** — [`create_ticket`](../../src/api/routes.py#L21) receives a
   [`TicketIn`](../../src/api/routes.py#L12) body. Both `subject` and `body` are required
   strings; FastAPI rejects anything else with `422`.
3. **Classification** — [`TicketService.create_ticket`](../../src/core/service.py#L12) joins
   subject and body with a newline and calls
   [`TicketClassifier.predict`](../../src/classifier/model.py#L24). Before scoring, the text
   is lowercased, whitespace is collapsed and it is cut to 2,000 characters
   ([`_clean`](../../src/classifier/model.py#L21)).
4. **Team choice** — the model's highest-scoring index is mapped to a name through
   [`TEAMS`](../../src/classifier/labels.py#L1) (`billing`, `technical`, `account`,
   `general`). If the confidence is below `CONFIDENCE_THRESHOLD`, the service replaces the
   team with `FALLBACK_TEAM` ([service.py#L15-L16](../../src/core/service.py#L15-L16)).
5. **Persist** — [`TicketRepo.insert`](../../src/db/repo.py#L8) inserts the row and returns
   the new id. `status` defaults to `open`.
6. **Response** — `{"id": …, "team": …, "confidence": …}`. The confidence is the model's
   original score even when the fallback team was used. The form shows "Routed to *team*".

## Files involved

| File | Role in this feature |
|---|---|
| [`web/src/TicketForm.tsx`](../../web/src/TicketForm.tsx) | Collects subject and body, shows the routed team |
| [`web/src/api.ts`](../../web/src/api.ts) | Sends the POST request |
| [`src/api/routes.py`](../../src/api/routes.py) | Validates the body, hands off to the service |
| [`src/core/service.py`](../../src/core/service.py) | Applies the confidence threshold and fallback |
| [`src/classifier/model.py`](../../src/classifier/model.py) | Cleans the text and scores it |
| [`src/classifier/labels.py`](../../src/classifier/labels.py) | Maps model output positions to team names |
| [`src/db/repo.py`](../../src/db/repo.py) | Inserts the ticket |

## Key logic and rules

- **Fallback on low confidence:** a prediction with confidence *strictly below* the
  threshold goes to the fallback team. With the defaults, confidence `0.49` goes to
  `general` and `0.5` keeps the model's team.
- **The order of `TEAMS` is part of the model contract:** index *n* of the model output
  means `TEAMS[n]`. Reordering the list silently changes routing; adding a team needs a
  retrained model (see [Add a team](../how-to/add-a-team.md)).
- **One shared model:** the classifier is created once at startup
  ([`startup`](../../src/main.py#L15)). Its docstring says it is not thread-safe, but FastAPI
  runs plain `def` endpoints in a thread pool, so concurrent requests can call `predict` at
  the same time.

> ⚠️ **Unclear:** whether concurrent `predict` calls are actually safe with this
> TorchScript model, given the "not thread-safe" note in
> [`TicketClassifier`](../../src/classifier/model.py#L14).

- **Errors:** a database or model failure surfaces as an unhandled exception (`500`). The
  web form doesn't catch the error thrown by `submitTicket`, so the user sees nothing.

> 📝 **Needs input:** why the default threshold is `0.5`, and whether it was tuned on real data.

## Data

- `tickets`: one row inserted per submission with `subject`, `body`, `team`, `confidence`.
  See [Data model](../data-model.md#tickets).

## Configuration

| Setting | Effect here |
|---|---|
| [`CONFIDENCE_THRESHOLD`](../configuration.md#api-settings) | Minimum confidence to keep the model's team |
| [`FALLBACK_TEAM`](../configuration.md#api-settings) | Team used below the threshold |
| [`MODEL_PATH`](../configuration.md#api-settings) | Which TorchScript model is loaded at startup |
| [`VITE_API_URL`](../configuration.md#web-settings) | Where the web form sends requests |

## Where to change things

- **Change routing strictness** → `CONFIDENCE_THRESHOLD`, no code change.
- **Add a rule before or after the model** (e.g. keywords that force a team) →
  [`TicketService.create_ticket`](../../src/core/service.py#L12), between `predict` and `insert`.
- **Change how text is prepared for the model** → [`_clean`](../../src/classifier/model.py#L21).
  It must match how the model was trained.
- **Add fields to a ticket** → `TicketIn`, `TicketRepo.insert`, and a migration
  (see [Add an endpoint](../how-to/add-an-endpoint.md) for the layering).

## Tests

[`test_low_confidence_falls_back`](../../tests/test_service.py#L23) checks that a `0.2`
prediction is routed to `general`. Nothing tests the high-confidence path, the exact
threshold boundary, the route, or the SQL.

## Related

- [View and reassign tickets](view-and-reassign.md)
- [API: POST /tickets](../api.md#post-tickets)
- [Architecture](../architecture.md)

<!-- codedocs:footer:start -->

---
<sub>Generated by code-to-docs from `fce5273` on 2026-12-18. Remove the <code>codedocs:generated</code> marker at the top to stop regeneration of this page.</sub>
<!-- codedocs:footer:end -->
