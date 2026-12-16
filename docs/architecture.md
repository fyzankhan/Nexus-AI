# Architecture

Nexus AI is intentionally a two-process local development application:

- `frontend/` is a Vite-built React single-page application.
- `backend/` is a modular FastAPI application. Feature routers live below `app/features/`.
- PostgreSQL runs in the only container managed by `docker-compose.yml`.

The backend currently exposes a database-backed health check at `GET /api/v1/health`. Future features can add routers and SQLAlchemy models without introducing a second service boundary.
