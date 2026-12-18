<!-- codedocs:generated -->
# API

{{Base URL, auth, content type, error format, conventions.}}

## Endpoints

| Method | Path | Purpose | Handler |
|---|---|---|---|
| {{POST}} | `{{/tickets}}` | {{…}} | [`{{create_ticket}}`]({{../src/api/routes.py#L20}}) |

## {{POST /tickets}}

{{Purpose in one sentence.}} Feature: [{{Feature}}](features/{{feature}}.md).

**Request body**

| Field | Type | Required | Notes |
|---|---|---|---|
| `{{subject}}` | {{string}} | {{yes}} | {{…}} |

**Response** `{{200}}`

```json
{{example}}
```

**Errors**

| Status | When |
|---|---|
| {{404}} | {{…}} |

**Example**

```bash
{{curl …}}
```

## CLI

{{Commands, flags, env needed, exit codes — if any.}}
