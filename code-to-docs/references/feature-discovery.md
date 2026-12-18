# Feature discovery

How to turn the scan into a feature list and trace each feature through the code. A
"feature" here is something a user, operator or calling system can do or rely on, such as
"Submit a ticket", "Automatic routing" or "Nightly invoice export". It is not a folder or
a class.

## 1. Start from entry points

`summary.md` lists entry points by type. Each is where some behaviour begins:

| Type | Usually means |
|---|---|
| `http` / `http-controller` | API or web feature, grouped by resource or route prefix |
| `cli` / `main` | a command, a service process, or a tool |
| `job` | scheduled or background work |
| `consumer` | reaction to a message or event |
| `rpc` / `graphql` | API feature, grouped by service or type |
| `ui` | screens or the app shell (frontend / Android) |
| `startup` | wiring; rarely a feature by itself, but it shows how parts connect |

If the scan found few or no entry points, check `references/stack-hints.md` for your
framework, grep for its registration pattern, and read the main/bootstrap file. A library
has no entry points: its features are the capability areas of its public API (see below).

## 2. Group into features

- Group routes by resource and intent: `POST /tickets`, `GET /tickets/{id}` →
  "Submit and view tickets". `POST /tickets/{id}/reassign` → "Manual reassignment"
  if it has its own logic, otherwise the same feature.
- A background job, consumer or worker that does distinct work is its own feature
  ("Stale ticket escalation"), even when it shares tables with an API feature.
- Behaviour that happens *inside* another flow but has substantial logic of its own can be
  a feature ("Automatic routing" inside ticket creation). This is often what readers most
  want explained.
- Cross-cutting concerns (auth, logging, error handling, caching, rate limiting) go in
  `architecture.md` under "Cross-cutting concerns". Promote one to a feature page only when
  it has real logic worth a walkthrough (e.g. a custom permission system).
- Aim for 3-12 features. Fewer than 3 usually means you grouped too coarsely; more than 12
  means split the docs by app or domain area (`features/billing/…`).

Name features in the user's words: verb-noun or capability ("Submit a ticket",
"Automatic routing", "Export reports"), not class names ("TicketService").

## 3. Trace each feature

For each feature, follow the main path and note file + line at every hop:

1. **Entry** - the route/command/job/handler and its input (request body, args, message).
2. **Validation and auth** - what is checked, what's rejected, which status/error.
3. **Core logic** - the service or domain code making decisions. Note branches,
   thresholds, fallbacks, retries.
4. **Side effects** - DB writes (which tables), messages published, external calls,
   files written, caches touched.
5. **Output** - response shape, return value, or resulting state.

Tracing technique: open the handler, find the first call into project code, open that, and
repeat until you reach a boundary (database, HTTP client, queue, filesystem, framework). Use
the manifest's `internal_deps` / `dependents` and grep for symbol names to jump between
files. Read tests named after the files involved: they show intended behaviour and
edge cases, and give real examples.

Record for the plan:

```markdown
### Automatic routing
- Entry: POST /tickets → src/api/routes.py#L20 (create_ticket)
- Path: routes.create_ticket → TicketService.create_ticket → TicketClassifier.predict → TicketRepo.insert
- Files: src/api/routes.py, src/core/service.py, src/classifier/model.py, src/db/repo.py
- Key logic: confidence below CONFIDENCE_THRESHOLD → FALLBACK_TEAM
- Data: tickets (insert)
- Questions: why 0.5? (📝)
```

## Libraries and SDKs

No routes or mains: features are what a caller can do with the public API. Group
exported modules, classes and functions by capability ("Parse JSON", "Serialize custom
types", "JSON Pointer and Patch"). Entry = the public function or class; trace to the
internals that do the work. `api.md` becomes the public API reference.

## Frontends and mobile apps

Features are user flows: "Sign in", "Submit a ticket", "Browse the catalogue". Entry = the
route/screen/activity; trace to state management and the API calls it makes, and link
to the backend feature if it lives in the same repo.

## Monorepos

One section per app or service in `docs/README.md`, feature folders per app
(`docs/features/<app>/…`), and an architecture page that shows how the apps talk to each
other. Ask the user which apps matter if there are many.
