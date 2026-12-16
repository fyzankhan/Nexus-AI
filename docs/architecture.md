# Architecture

Nexus AI is intentionally a two-process local development application:

- `frontend/` is a Vite-built React single-page application.
- `backend/` is a modular FastAPI application. Feature routers live below `app/features/`.
- PostgreSQL runs in the only container managed by `docker-compose.yml`.

The backend currently exposes a database-backed health check at `GET /api/v1/health`. Future features can add routers and SQLAlchemy models without introducing a second service boundary.

Document ingestion is intentionally synchronous for this phase. `app/features/documents/` owns upload, extraction, chunking, embedding, Blob Storage, and Azure AI Search integration. A document is marked `failed` with an error message when any ingestion step fails, and can be retried from the stored Blob object. No queue, worker, Redis, or additional service is required.
