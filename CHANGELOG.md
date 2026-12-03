# Changelog

All notable changes to this template are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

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
