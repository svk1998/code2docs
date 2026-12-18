<!-- codedocs:generated -->
# Architecture

{{1-2 paragraphs: architectural style and the main flow of data.}}

## Components

```mermaid
flowchart LR
  {{client["Client"]}} --> {{api["API"]}}
  {{api}} --> {{db[("Database")]}}
```

| Component | Responsibility | Code |
|---|---|---|
| {{API}} | {{…}} | [`{{src/api/}}`]({{../src/api/}}) |

## Main flow: {{name}}

```mermaid
sequenceDiagram
  participant {{C}} as {{Client}}
  {{C}}->>{{A}}: {{request}}
```

{{Short narrative.}} Details: [{{Feature}}](features/{{feature}}.md).

## Layers and boundaries

{{Which layer calls which; note violations seen.}}

## Tech stack

| Concern | Technology | Configured in |
|---|---|---|
| {{Web framework}} | {{…}} | {{…}} |

## Cross-cutting concerns

- **{{Error handling}}:** {{how and where}}

## Deployment and runtime

{{Processes, start commands, scaling notes.}}

## Design decisions

- **{{Decision}}** — {{consequence}}. {{Rationale, or:}}
  > 📝 **Needs input:** {{why was this chosen?}}

## Related

- [Code map](code-map.md)
- [Data model](data-model.md)
