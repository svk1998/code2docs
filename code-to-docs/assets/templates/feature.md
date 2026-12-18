<!-- codedocs:generated -->
# {{Feature name}}

{{1-3 sentences from the user's point of view: what happens, and who or what triggers it.}}

## How it works

```mermaid
sequenceDiagram
  participant {{R}} as {{routes.py}}
  participant {{S}} as {{service.py}}
  {{R}}->>{{S}}: {{create_ticket()}}
```

1. {{Step}} — [`{{symbol}}`]({{../../path/to/file.py#L10}})
2. {{Step}}

## Files involved

| File | Role in this feature |
|---|---|
| [`{{file.py}}`]({{../../path/to/file.py}}) | {{role}} |

## Key logic and rules

- **{{Rule}}:** {{what, when, consequence}} ([`{{symbol}}`]({{…#L…}}))

## Data

- {{Table}} — {{read/written how}}. See [Data model](../data-model.md#{{table}}).

## Configuration

| Setting | Effect here |
|---|---|
| [`{{ENV_VAR}}`](../configuration.md#{{anchor}}) | {{effect}} |

## Where to change things

- **{{To change …}}** → {{place}}

## Tests

{{Which tests cover this, what they check, notable gaps.}}

## Related

- [{{Other feature}}]({{other-feature.md}})
- [API: {{endpoint}}](../api.md#{{anchor}})
