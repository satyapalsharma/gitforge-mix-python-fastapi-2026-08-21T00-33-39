# Changelog

All notable changes to this project will be documented in this file.

This format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-01-01

### Added

- Initial project scaffolding with FastAPI and SQLite.
- Async SQLAlchemy ORM setup with declarative base.
- User authentication with JWT tokens (OAuth2 password bearer).
- Team management endpoints (create, list, get).
- Sprint management nested under teams.
- Task management with assignment and status tracking.
- Pydantic v2 schemas for request/response validation.
- Pydantic Settings for environment configuration.
- Health check endpoint at `/`.
- Alembic migration support.
- Test suite with pytest and httpx.
- Structured logging with `app.core.logger`.

[1.0.0]: https://github.com/your-org/team-task-api/releases/tag/v1.0.0
