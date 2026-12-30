# component-template

[Copier](https://copier.readthedocs.io/) template that generates a [Necsora](https://necsora.com) component already compliant with the [Necsora conventions](https://github.com/necsora-community/necsora-core/tree/main/docs).

## Create a component

```bash
pipx install copier          # or: uv tool install copier
copier copy gh:necsora-community/component-template my-component
```

Copier asks a few questions (name, description, multi-tenancy, Python version) and generates a project that works immediately:

```bash
cd my-component
make install && make test    # 30+ tests, no external services needed
make dev                     # http://localhost:8080/docs
```

Non-interactive generation (CI, scripts, agents):

```bash
copier copy --defaults \
  --data component_name=member-notes \
  --data "description=Notes attached to association members" \
  gh:necsora-community/component-template member-notes
```

## What you get

| Area | Included |
|---|---|
| Manifest | `component.yaml` filled in from your answers |
| API | FastAPI app on [`necsora-core`](https://github.com/necsora-community/necsora-core), versioned under `/v1`, OpenAPI contract in `api/openapi.yaml` |
| Errors | Problem Details (RFC 9457) everywhere, internal details never leaked |
| Auth | OIDC bearer tokens, scopes `<name>:read` / `<name>:write`; multi-tenant components take the customer tenant from the `tid` claim and the application tenant from `/v1/tenants/{tenantId}/...` |
| Data | SQLAlchemy 2 + Alembic, dedicated Postgres schema per component, migrations at startup |
| Health | `/health`, `/ready` (checks the database), `/version` |
| Observability | JSON logs with correlation and tenant ids; hourly usage per customer and tenant (`GET /v1/usage`); OpenTelemetry tracing via the `otel` extra |
| Events | CloudEvents through a transactional outbox, relayed to NATS JetStream; idempotent consumers in `handlers.py`; JSON Schemas and AsyncAPI in `events/` |
| Agents | MCP server at `/mcp`: every API operation is a tool, with the same auth, scopes and errors |
| Example | An `items` resource with CRUD, cursor pagination, customer and tenant isolation and events, to copy and replace |
| Tests | API, tenancy, auth, migrations, events, MCP (real client), manifest consistency, contract vs implementation, Schemathesis property-based contract tests |
| Spec-driven | GitHub Spec Kit set up, with a constitution; `make spec-init` adds the TDD extension |
| Secrets | Stored in a secret manager and injected as environment variables: `make dev-secrets`, `make up-secrets` |
| Runtime | Multi-stage `Dockerfile` (non-root), `docker-compose.yaml` with Postgres and NATS |
| CI | Calls the shared workflow in [`necsora-community/necsora-core`](https://github.com/necsora-community/necsora-core/blob/main/docs/workflows.md) |
| Legal | AGPL-3.0 `LICENSE` and `NOTICE` with the Necsora attribution |

## Update a component when the template changes

Every generated component records the template version in `.copier-answers.yml`. To bring in template improvements:

```bash
copier update                    # latest released version
copier update --vcs-ref v0.2.0   # a specific version
```

Copier re-applies the template and merges the changes with your code; conflicts are shown like in a git merge. Commit your work before updating.

## Versioning

Template versions are git tags (`v0.1.0`, `v0.2.0`, …) following Semantic Versioning. See [`CHANGELOG.md`](CHANGELOG.md).

## Roadmap

- **v0.4**: Release workflow (image on GHCR, tags), `Idempotency-Key` support, event schema validation at publish time

## Developing the template

```bash
pip install copier pytest
./scripts/test-template.sh     # generates sample components and runs their checks
```

## License

[GNU AGPL-3.0](LICENSE), with the attribution requirement in [`NOTICE`](NOTICE). Components generated from this template carry the same license and notice.
