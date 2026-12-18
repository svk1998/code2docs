<!-- codedocs:generated -->
# Data model

{{Storage technologies and what each holds.}}

```mermaid
erDiagram
  {{TICKET}} {
    {{int id PK}}
  }
```

## {{table}}

{{Purpose.}} Defined in [`{{001_init.sql}}`]({{../migrations/001_init.sql}}).

| Column | Type | Constraints | Meaning |
|---|---|---|---|
| `{{id}}` | {{serial}} | {{PK}} | {{…}} |

**Indexes:** {{name — which query uses it}}

**Written by:** {{links}} · **Read by:** {{links}}

## Lifecycle

```mermaid
stateDiagram-v2
  [*] --> {{open}}
```

## Migrations

{{Where they live, how to add and apply one.}}

## Key domain types

| Type | Meaning | Defined in |
|---|---|---|
| `{{Prediction}}` | {{…}} | [`{{model.py}}`]({{../src/classifier/model.py#L9}}) |
