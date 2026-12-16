# Architecture

Nexus AI is intentionally a two-process local development application:

- `frontend/` is a Vite-built React single-page application.
- `backend/` is a modular FastAPI application. Feature routers live below `app/features/`.
- PostgreSQL runs in the only container managed by `docker-compose.yml`.

The backend currently exposes a database-backed health check at `GET /api/v1/health`. Future features can add routers and SQLAlchemy models without introducing a second service boundary.

Document ingestion is intentionally synchronous for this phase. `app/features/documents/` owns upload, extraction, chunking, embedding, Blob Storage, and Azure AI Search integration. A document is marked `failed` with an error message when any ingestion step fails, and can be retried from the stored Blob object. No queue, worker, Redis, or additional service is required.

The Agents page uses a single Microsoft Foundry prompt agent. Foundry requests function tools, while `app/features/agents/` validates and executes those tools locally against PostgreSQL. Ticket creation is represented as an `awaiting_approval` tool call until the user approves or rejects it.
