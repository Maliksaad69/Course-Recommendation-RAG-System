# Changelog

All notable changes to the **NASTP Course Recommendation RAG System** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-08-22

### Added
- **Structured JSON Logging**: Implemented `structlog` JSON logger across backend API routes.
- **Python Lockfile**: Generated `backend/requirements.lock` via `uv` for reproducible backend dependency installs.
- **Expanded Test Suite & Coverage Enforcer**: Added `test_config.py` and `test_providers.py`, raising test coverage to >70% with CI `--cov-fail-under=70` enforcement.
- **Security Audits in CI**: Added `pip-audit` and `npm audit` steps in `.github/workflows/ci.yml`.
- **JWT User Authentication & Management**: Added `/auth/register`, `/auth/login`, and protected `/auth/me` endpoints in `backend/auth.py` and `backend/api.py`.
- **Role-Based Access Control (RBAC)**: Added `require_role` dependency guard and protected `/admin/reingest` route with unit tests in `test_rbac.py` (raising total test coverage to 83.42%).
- **Review-to-Course Matching Test Coverage**: Added `backend/tests/test_review_matching.py` with `sample_catalog_data` fixture in `conftest.py`.
- **Query Metadata Filtering**: Extended `QueryRequest` and `QueryResponse` with optional payload metadata filtering (e.g., filtering by course code or instructor).
- **Bounded In-Memory LRU Cache**: Replaced raw module dict with `BoundedLRUCache` (maxsize=256) preventing memory growth and adding eviction tests.
- **Sentry Error Tracking**: Integrated `sentry-sdk` optional exception monitoring in `backend/api.py` gated by `SENTRY_DSN`.
- **Dependabot Automation**: Added `.github/dependabot.yml` configuring weekly automated update PRs for `pip`, `npm`, and `github-actions`.
- **Root-level Dockerfile & Compose Integration**: Created `backend/Dockerfile` and configured `docker-compose.yml` for containerized backend builds.
- **Root `.env.example`**: Added complete environment variable template matching `backend/config.py`.
- **Contributing Guidelines**: Added `CONTRIBUTING.md` detailing contribution workflows, linting, and testing standards.

### Changed
- Replaced frontend test DOM environment with `happy-dom` to ensure clean container CI test runs.
- Consolidated multi-tier review matching in `CourseRAGSystem` with `_match_candidate_key` helper function.

## [1.0.0] - 2026-08-17

### Added
- Initial release of NASTP Course Recommendation & RAG System with Qdrant vector DB, FastEmbed (`BAAI/bge-small-en-v1.5`), FastAPI, and React glassmorphism frontend.
