# Nexus AI

Nexus AI is an enterprise knowledge and AI assistant workspace. This phase provides a clean dashboard shell and a small FastAPI/PostgreSQL foundation for future knowledge, agent, and evaluation features.

## Repository structure

```text
frontend/       React 19 + TypeScript + Vite dashboard
backend/        FastAPI + SQLAlchemy + Alembic API
docs/           Project documentation
docker-compose.yml
```

## Prerequisites

- Node.js 20 or newer and npm
- Python 3.11 or newer
- Docker Desktop (or Docker Engine with Compose)

## Local setup

Copy the environment examples:

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

On Windows PowerShell, use `Copy-Item backend/.env.example backend/.env` and the equivalent frontend command.

Start PostgreSQL:

```bash
docker compose up -d postgres
docker compose ps
```

PostgreSQL is exposed at `localhost:5432` with database `nexus_ai`, user `nexus`, and password `nexus` by default.

Start the backend:

```bash
cd backend
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

The API is available at `http://localhost:8000`; interactive docs are at `/docs`.

In a second terminal, start the frontend:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The frontend uses `VITE_API_URL` from `frontend/.env` to reach the backend.

### 5. Configure Azure OpenAI through Azure AI Foundry

The chat feature uses the official OpenAI Python SDK's `AzureOpenAI` client. In Azure AI Foundry, deploy a chat-capable model and copy its endpoint, API key, API version, and deployment name into `backend/.env`:

```dotenv
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-azure-openai-api-key
AZURE_OPENAI_API_VERSION=2024-10-21
AZURE_OPENAI_DEPLOYMENT=your-chat-deployment-name
AZURE_OPENAI_TIMEOUT_SECONDS=60
```

Restart the backend after changing these values. Do not commit `.env` files or Azure credentials.

## Chat API

- `POST /api/v1/conversations` creates a conversation.
- `GET /api/v1/conversations` lists conversations.
- `GET /api/v1/conversations/{id}` returns a conversation and message history.
- `DELETE /api/v1/conversations/{id}` deletes a conversation and its messages.
- `POST /api/v1/conversations/{id}/messages/stream` accepts `{ "content": "..." }` and returns an SSE stream.

The stream emits `delta`, `done`, and `error` events. Assistant messages persist model, token usage, and response latency.

## Verification

With PostgreSQL and the backend running:

```bash
curl http://localhost:8000/api/v1/health
```

The response should report both the API and database as healthy. With Azure configured, open `/chat`, create a conversation, and send a message to verify the complete database → backend → Azure model → streamed frontend flow. Verify the frontend build with `cd frontend && npm run build`.

To stop PostgreSQL, run `docker compose down`. Use `docker compose down -v` only when intentionally removing the local database volume.

## Future scope

Overview, Chat, Documents, Agents, Evaluation, and Settings routes are intentionally placeholders for the next phase. There are no AI integrations, background workers, microservices, or extra infrastructure in this foundation.
