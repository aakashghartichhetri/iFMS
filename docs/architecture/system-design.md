# iFindMySchool — System design

Status: proposed target architecture; only Phase 1 application and health endpoint are implemented on the inspected baseline.

```mermaid
flowchart TD
    U[Users] --> F[Next.js / React]
    F -->|Versioned REST / JSON| B[FastAPI modular monolith]
    B -->|SQLAlchemy / read role| D[(PostgreSQL + PostGIS)]
    S[Official data snapshots] --> P[Offline ingestion / validation]
    T[Teammate research artifacts] --> P
    P -->|Validated release / write role| D
```

## Boundaries

Next.js owns presentation and URL filters. FastAPI owns validation, application logic and database access. PostgreSQL/PostGIS owns relational and geographic integrity. Offline processing owns joins, normalization and historical aggregation. Use explicit versioned contracts so research can change independently. Start with a modular monolith, not microservices. Use server-side API calls initially; if browser cross-origin calls are added, configure narrow CORS rules.

## Request flow

User search -> Next.js -> FastAPI validates filters -> indexed database query -> Pydantic response -> frontend renders results. Empty, error and missing states are distinct. Precompute historical metrics outside requests. Never load entire raw CSVs per page. Bound page size (20 default, 100 maximum) and comparisons (4 schools). Limit map results by viewport and zoom; prefer aggregate layers.

## Proposed API

`GET /api/v1/health` exists. Proposed: `GET /api/v1/schools`, `/schools/{id}`, `/schools/{id}/metrics`, `/sites/{id}/metrics`, `/areas/{id}/metrics`, `/map/schools`, `/map/incidents`, `/compare`, `/research`, `/research/{id}`, `/sources`, `/sources/{id}` (all prefixed `/api/v1`). Use deterministic ordering and bounded filters. No public write endpoints. OpenAPI describes implemented contracts only.

## Reliability and deployment

Local Next.js + Uvicorn; later Docker Compose PostGIS. Production candidate: Vercel, compatible Python service, managed PostGIS, restricted batch ingestion. Use HTTPS, least privilege, separate migration/ingestion/read credentials, private DB or restricted networking, timeouts, structured logs, readiness checks, backups, atomic publication and rollback. No secrets or raw person-level data in public responses. Avoid user accounts until required. Target WCAG 2.2 AA; p95 ordinary API <500 ms and LCP <=2.5s at p75 are provisional targets, not measured results. Verify with tests and representative workloads. Provider and runtime support remain to be selected.
