# Changelog

All notable changes to this template are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Removed
- The references to the retired Necsora catalog in the documents and manifests of generated components

## [0.12.1] - 2026-12-31

### Fixed
- A long component description no longer makes the generated code fail the line length check

## [0.12.0] - 2026-12-31

### Added
- Generated components carry a copy of the Necsora documents in `docs/`, and `AGENTS.md` asks agents to read the development standards and technical conventions before changing anything

## [0.11.1] - 2026-12-30

### Changed
- necsora-core 0.13.0

## [0.11.0] - 2026-12-30

### Added
- A frontend, served by the component from its image
- `make up` starts the component with what it requires (`necsora-identity`), behind a gateway
- necsora-core 0.12.0

### Upgrading
`make up` now starts the composition and needs `deploy/.env`; `docker compose up` still starts the component alone.

## [0.10.3] - 2026-12-30

### Changed
- necsora-core 0.11.0

## [0.10.2] - 2026-12-30

### Changed
- necsora-core 0.10.0

## [0.10.1] - 2026-12-30

### Changed
- necsora-core 0.9.0, which now holds the former necsora-conventions: the manifest is validated with it

## [0.10.0] - 2026-12-29

### Added
- Multi-tenant components: Row-Level Security on PostgreSQL limits requests and event consumers to their tenant's rows

### Changed
- **Breaking:** the tests of generated components run on PostgreSQL only (`TEST_DATABASE_URL`, or a container started by `make test`)
- The CI of generated components is in their own workflow, with a PostgreSQL service

### Fixed
- A NUL character in the input is a 422 instead of a 500

### Upgrade
- The database user needs `CREATEROLE`
- A component that added its own migrations must renumber `0008_row_level_security.py` after them (one head), and call `enable_tenant_rls` for its own tables with tenant data

## [0.9.1] - 2026-12-27

### Fixed
- Generated components use necsora-core 0.8.1: an unreachable identity provider gives 503

## [0.9.0] - 2026-12-27

### Added
- Spec Kit 1.4.7 is set up for Claude Code (`.specify/`, `.claude/skills/`), with a constitution in every generated component. `make spec-init` now only adds the TDD extension

### Changed
- `AGENTS.md` of generated components lets agents publish a release once tests and CI pass, without asking.

## [0.8.1] - 2026-12-27

### Fixed
- The Docker image contains `LICENSE` and `NOTICE`, in `/licenses/`

Existing components: `copier update`.

## [0.8.0] - 2026-12-27

Follows necsora-core 0.8.0.

### Changed
- **Breaking:** requires necsora-core 0.8.0 (was 0.7.0). Its tables (outbox, processed events, usage, call log, module installations) get the primary key `id_<table>` from a sequence, `created_by` and `updated_by`; `outbox.id` is now `event_id` and `usage_calls.id` is `call_id`.

### Upgrading a component generated from an older version
Back up the database and stop the component. Migration `0007_library_table_keys.py` rebuilds those tables and keeps their rows. If you added your own migrations, set the `down_revision` of `0007` to the last of them.

## [0.7.0] - 2026-12-27

### Changed
- **Breaking:** the example `items` table has the primary key `id_items` from the sequence `seq_items`, and records `created_by` and `updated_by`. Its public identifier is now the column `item_id`; the API does not change.
- `AGENTS.md` of generated components states the rules for database tables.

The tables of necsora-core (outbox, usage, module installations) keep their old keys until the component moves to a library release that changes them.

### Upgrading a component generated from an older version
Back up the database. Migration `0006_items_keys.py` rebuilds `items` and keeps its rows. If you added your own migrations, set the `down_revision` of `0006` to the last of them. If you removed or changed `items`, delete `0006` and apply the rules to your own tables.

## [0.6.1] - 2026-12-26

### Added
- Generated components include `AGENTS.md` and `CLAUDE.md`: instructions for agents, following the Necsora development standards

### Fixed
- `test_create_and_delete_publish_events` failed now and then: it now waits for the outbox rows to be marked as published.

## [0.6.0] - 2026-12-23

Follows necsora-core 0.7.0.

### Changed
- Requires necsora-core 0.7.0 (was 0.6.0).

### Added
- Multi-tenant components can be installed and uninstalled per application tenant: `GET`/`PUT`/`DELETE /v1/tenants/{tenantId}/installation` (`installation.py`, migration `0005`). Uninstalling closes the tenant and keeps its data; `purge=true` deletes it.

### Upgrading a component generated from an older version
Add the `module_installations` migration (`0005_module_installations.py`), `installation.py` and its router, and move to necsora-core 0.7.0.

## [0.5.0] - 2026-12-20

Follows necsora-core 0.6.0.

### Changed
- Requires necsora-core 0.6.0 (was 0.5.0).

### Added
- Call log in multi-tenant components: every call to a `/v1` operation is kept in the `usage_calls` table (migration `0004`): when, customer, tenant, user, agent token, operation, path, status, duration. Never the content. `GET /v1/calls` (`listCalls`, account-level) lists the caller's own calls newest first; rows are deleted after `USAGE_CALL_RETENTION_DAYS` (90 by default).

### Upgrading a component generated from an older version
Add the `usage_calls` migration (`0004_usage_calls.py`) and move to necsora-core 0.6.0. Without the table the rows cannot be written; this is logged and requests are not affected.

## [0.4.0] - 2026-12-20

Follows necsora-core 0.5.0 and necsora-conventions 0.5.0 (two tenant levels and usage).

### Changed
- Requires necsora-core 0.5.0 (was 0.2.0). Its renames apply: `require_scopes(..., customer=True)` (was `tenant=True`), `LocalIssuer.headers(customer=...)` (was `tenant=`), and `Principal.customer_id`.
- **Multi-tenant components** (`multi_tenant: true`): the example resource lives under `/v1/tenants/{tenantId}/items`. The customer tenant comes from the token and the application tenant from the path (`TenantDep`); `items` has `customer_id` and `tenant_id` columns (migration `0001`) and every query filters by both. Events carry `customerid` and `tenantid`.
- Single-tenant components have no tenant columns and the operations stay under `/v1/items`.
- Tests: the `auth` fixture takes `customer=`, a `base` fixture gives the path prefix, and new tests cover customer isolation, application-tenant isolation and the tenant-id pattern.

### Added
- Hourly usage per customer and application tenant in multi-tenant components: `UsageMeter` in `main.py`, `usage_hourly` table (migration `0003`), `GET /v1/usage` (`getUsage`, an account-level operation) and `tests/test_usage.py`.
- `component.yaml` and `api/openapi.yaml` declare the `tenantId` parameter and the usage operation.

### Upgrading a component generated from an older version
Components keep what they were generated with. To move one to the new tenancy follow the upgrade notes of necsora-core 0.4.0 and the necsora-identity 0.2.0 migration (`0003_multi_tenant.py`) as a worked example.

## [0.3.0] - 2026-12-09

### Added
- Secrets kept in a secret manager: `make dev-secrets`, `make up-secrets` (set `SECRETS_RUN`), and a "Secrets" section in the component README

### Changed
- `docker-compose.yaml` reads `POSTGRES_PASSWORD` from the environment, with a local-only default

## [0.2.0] - 2026-12-03

### Added
- Events: `item.created` / `item.deleted` published through the transactional outbox (necsora-core 0.2), migration `0002`, JSON Schemas and AsyncAPI in `events/`, `handlers.py` for consumers, `BUS_URL`
- MCP server at `/mcp` generated from the API operations
- Schemathesis property-based contract tests; tests for events and for MCP with the official client
- `make spec-init`: GitHub Spec Kit with the TDD extension
- NATS JetStream in `docker-compose.yaml`
- `400 Bad Request` documented for malformed JSON bodies (found by Schemathesis)

### Changed
- Tests use a temporary SQLite file instead of a shared in-memory connection
- Requires necsora-core 0.2.0

## [0.1.0] - 2026-12-03

### Added
- Copier questionnaire: name, description, organization, maintainer, multi-tenancy, Python version
- FastAPI component on necsora-core with an example `items` resource
- SQLAlchemy + Alembic with a dedicated Postgres schema per component
- OpenAPI contract and tests that keep it aligned with the implementation
- Dockerfile, docker-compose with Postgres, Makefile, CI calling the shared workflow
- AGPL-3.0 LICENSE and NOTICE
