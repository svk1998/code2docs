<!-- codedocs:generated -->
# Getting started

{{One sentence: what you'll have running at the end.}}

## Prerequisites

| Tool | Version | Source |
|---|---|---|
| {{Python}} | {{3.11}} | [`{{Dockerfile}}`]({{../Dockerfile}}) |

Services: {{PostgreSQL 16 (see docker-compose.yml)}}

## Setup

```bash
{{git clone … && cd …}}
{{install dependencies}}
{{cp .env.example .env}}
{{start services / run migrations}}
```

## Run

```bash
{{start command}}
```

{{How to tell it's working: URL, port, health check, log line.}}

## Test

```bash
{{test command}}
{{run a single test}}
```

## Common tasks

| Task | Command |
|---|---|
| {{Lint}} | `{{…}}` |

## Troubleshooting

- **{{Symptom}}** — {{cause in the code and fix}}

## Related

- [Configuration](configuration.md)
- [Architecture](architecture.md)
