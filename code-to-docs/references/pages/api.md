# API reference - `docs/api.md`

**Reader:** someone calling the system: a frontend dev, another team, a script author,
or a library user.
**Question:** What can I call, with what input, what do I get back, and what errors?
**Write it:** when there is an HTTP/RPC/GraphQL/CLI surface or a public library API.
Split into `docs/api/README.md` + a page per resource when it passes ~250 lines.
**Skeleton:** `assets/templates/api.md`

## Evidence

Entry points from the scan, handler code, request/response models (Pydantic, DTOs,
TypeScript interfaces, protobuf), validation, error handling and status codes, auth
middleware, OpenAPI/Swagger files if present (link them; they're the canonical spec),
tests that call the API (best source of real examples).

## Sections

1. **Overview:** base URL/port from config, auth method, content type, error format,
   versioning, pagination conventions; only what exists.
2. **Endpoint summary table:** method, path, purpose, handler link.
3. **One section per endpoint** (or per CLI command / public function):
   - purpose in one sentence
   - request: path/query params and body fields as a table (name, type, required, notes)
   - response: fields, with an example from tests or built from the model
   - errors: status codes / exceptions and when they happen
   - side effects worth knowing (creates ticket, sends email)
   - link to the feature page
4. **CLI:** commands, flags, environment needed, exit codes.
5. **Library API:** public classes/functions grouped by capability; signatures as in code.

## Do / don't

- Do give a runnable example per endpoint (`curl` or language snippet) built only from
  fields that exist.
- Do note when the frontend in the same repo calls an endpoint (link the client code).
- Don't document internal/private functions here.
- Don't guess status codes; if the framework default applies, say so ("FastAPI returns
  422 on validation errors").
