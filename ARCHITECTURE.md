# TaskFlow AI — Architecture

## 1. What this document is

This is the design contract for the project. Every later milestone (folder structure,
models, auth, CRUD, frontend, deployment) implements what's decided here. If an
interviewer asks "why did you structure it this way," the answer should be in this file.

## 2. System overview

TaskFlow AI is a three-tier web application:

- **Client** — React SPA (Vite) that talks to the backend only through a REST API.
- **API** — FastAPI application organized into four layers (routers → services →
  repositories → models), described below.
- **Persistence** — two databases used for different jobs, not out of trend-chasing but
  because the data shapes are genuinely different (see §4).

Request flow for a typical write, e.g. "create a task":

1. React calls `POST /api/v1/tasks` with a JWT in the `Authorization` header.
2. A **router** function receives the request, and FastAPI validates the body against a
   Pydantic schema before the function body even runs.
3. The router calls a **service** function, passing validated data and the current user
   (resolved from the JWT via a dependency).
4. The service applies business rules (e.g. "due date can't be in the past", "category
   must belong to this user") and calls a **repository** method to persist the row.
5. The repository is the only layer that imports SQLAlchemy/Motor directly. It returns
   an ORM object; the service maps it to a Pydantic response schema before returning.
6. The router returns that schema; FastAPI serializes it to JSON with the correct status
   code (`201 Created`).

## 3. Layered backend architecture

| Layer | Responsibility | Depends on | Must NOT do |
|---|---|---|---|
| `routers/` | HTTP concerns: path, method, status code, request/response schema, calling one service method | `services/`, `schemas/` | Contain business logic or query the DB directly |
| `services/` | Business logic, orchestration, validation that spans multiple entities | `repositories/` | Know about HTTP (no `Request`/`Response`, no status codes) |
| `repositories/` | Data access — the only place that writes ORM queries or Motor calls | `models/` | Contain business rules |
| `models/` | SQLAlchemy ORM classes = table definitions | — | Import services/routers (would create a cycle) |
| `schemas/` | Pydantic classes = the API's public contract (request bodies, response bodies) | — | Be the same class as the ORM model |

**Why bother with this separation for a portfolio project?** Two reasons that matter in
an interview:

1. **Testability.** Services can be unit-tested with a fake/mock repository — no database
   needed. Repositories can be integration-tested against a real test database without
   spinning up the HTTP layer.
2. **Swappability.** Because routers never import SQLAlchemy or Motor directly, the
   persistence layer (which repository implementation gets injected) can change without
   touching business logic or API contracts. This is the same reasoning behind the
   dual-database split in §4.

This is a pragmatic version of clean/hexagonal architecture — enough layering to be
defensible and interview-worthy, not so much that a 4-endpoint CRUD feature needs 12
files to trace.

## 4. Why two databases (polyglot persistence)

| Data | Store | Reasoning |
|---|---|---|
| Users, Tasks, Categories | **PostgreSQL** | Relational by nature (a task *belongs to* a user and *belongs to* a category), needs foreign-key integrity, and benefits from ACID transactions — e.g. "mark task complete and update the user's completion stats" should be all-or-nothing. |
| Notifications, Activity Logs, AI Suggestions | **MongoDB** | High write volume, schema that varies by event type (a "task overdue" notification and an "AI suggestion generated" notification don't share a shape), and nothing here needs joins or multi-document transactions. Document storage avoids sparse columns and migration churn every time a new notification type is added. |

This isn't "use two DBs to look impressive" — it's a genuine trade-off, and being able
to explain *why* a given entity landed in one store and not the other is one of the more
interview-friendly parts of this project. The repository pattern (§3) keeps this
decision isolated: a `NotificationRepository` wraps Motor calls, a `TaskRepository`
wraps SQLAlchemy calls, and neither the service layer nor the routers care which driver
is underneath.

## 5. Authentication strategy

- **Password storage:** bcrypt via Passlib, salted, never logged or returned in any
  response schema.
- **Tokens:** JWT access token (short-lived, ~30 min) signed with `HS256`. A refresh
  token (longer-lived, ~7 days) is used to obtain new access tokens without forcing
  re-login. This limits the damage window if an access token leaks, which is the
  standard justification an interviewer will expect.
- **Verification:** a FastAPI dependency (`get_current_user`) decodes and validates the
  token on every protected route, then loads the user via the repository layer. Routers
  declare this dependency instead of duplicating auth checks.
- **Secrets:** JWT signing key, DB URLs, and Mongo URI all come from environment
  variables via a `pydantic-settings` config object — never hardcoded, never committed.

## 6. API design conventions

- **Versioned prefix:** all routes live under `/api/v1/...` so breaking changes later
  don't require a big-bang migration for API consumers.
- **Status codes used deliberately**, not just `200` everywhere: `201` on create, `204`
  on delete, `401` vs `403` distinguished (unauthenticated vs unauthorized), `404` for
  missing resources, `422` for validation errors (FastAPI's default for Pydantic
  failures).
- **Pagination:** list endpoints (`GET /tasks`) accept `page`/`page_size` query params
  and return a wrapped response (`items`, `total`, `page`, `page_size`) rather than a
  bare array — this is what lets the frontend show "showing 1–20 of 143" instead of
  guessing.
- **Filtering & search:** implemented as query parameters (`status`, `priority`,
  `category_id`, `search`, `sort_by`, `order`) parsed and applied inside the repository
  layer, not the router — keeps query-building logic in one place and testable.
- **Consistent error shape:** every error response returns
  `{ "detail": "message", "error_code": "SOME_CODE" }` via a global exception handler,
  so the frontend can branch on `error_code` instead of parsing message strings.

## 7. Cross-cutting concerns

- **Dependency injection:** FastAPI's `Depends()` is used for DB sessions, the current
  user, and pagination params — this is what makes the layered architecture in §3
  actually testable (swap a dependency, not the code).
- **Middleware:** CORS (restricted to the frontend origin, not `*`), and a lightweight
  request-logging middleware that writes structured logs (method, path, status, latency).
- **Migrations:** Alembic manages every PostgreSQL schema change — no `create_all()` in
  production code paths, so schema history is reviewable and reversible.
- **Config:** one `Settings` class (pydantic-settings) reads `.env`; a `.env.example`
  is committed, the real `.env` is gitignored.

## 8. What's deliberately left simple

To keep this buildable and explainable in an internship interview, some things are
intentionally *not* over-engineered:

- AI suggestions are rule-based (documented thresholds, not an LLM call) — explained
  honestly as "rule-based, with a clear seam to swap in an LLM later" rather than
  pretending otherwise.
- No microservices — this is a modular monolith, which is the correct choice at this
  scale and is itself a good interview talking point (knowing *when not* to over-split
  a system).
- No message queue — notification writes happen synchronously from the service layer;
  the repository abstraction means this could move to an async task/queue later without
  changing the API contract.

## 9. High-level request flow (visual)

See the architecture diagram shared alongside this document: client → routers → services
→ repositories → PostgreSQL / MongoDB.

---

**Next milestone (2 — Folder Structure)** will turn §3–§4 into the actual `backend/app/`
and `frontend/src/` directory trees with a one-line purpose comment per folder.
