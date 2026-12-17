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
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=your-embedding-deployment-name
AZURE_OPENAI_EMBEDDING_DIMENSIONS=1536
AZURE_STORAGE_CONNECTION_STRING=your-azure-storage-connection-string
AZURE_STORAGE_CONTAINER=nexus-documents
AZURE_SEARCH_ENDPOINT=https://your-search-service.search.windows.net
AZURE_SEARCH_API_KEY=your-azure-search-admin-key
AZURE_SEARCH_INDEX=nexus-document-chunks
DOCUMENT_CHUNK_SIZE=1200
DOCUMENT_CHUNK_OVERLAP=200
RAG_TOP_K=5
RAG_SEARCH_MODE=hybrid
RAG_SEMANTIC_CONFIGURATION=
RAG_MINIMUM_SCORE=0
FOUNDRY_PROJECT_ENDPOINT=https://your-resource.services.ai.azure.com/api/projects/your-project
FOUNDRY_AGENT_NAME=nexus-enterprise-assistant
FOUNDRY_MODEL_DEPLOYMENT=your-foundry-model-deployment
FOUNDRY_TIMEOUT_SECONDS=60
```

Restart the backend after changing these values. Do not commit `.env` files or Azure credentials.

### Observability and evaluation

Set `APPLICATIONINSIGHTS_CONNECTION_STRING` to export FastAPI, Azure SDK, metrics, and logs through the supported Azure Monitor OpenTelemetry distro. Requests receive an `X-Request-ID` correlation header; logs and persisted request metrics contain the ID but never request bodies, credentials, or document content.

The Overview page reports measured request counts, errors, token usage, tool executions, and latency. Model cost is explicitly an estimate calculated from `MODEL_INPUT_COST_PER_1K` and `MODEL_OUTPUT_COST_PER_1K`; it is not an Azure billing value.

The Evaluation page runs the seeded HR and IT dataset using the Azure AI Evaluation SDK evaluators for groundedness, relevance, answer similarity, and retrieval quality. It also computes citation accuracy by comparing returned source filenames with each item's expected sources. Configure Azure OpenAI and upload the sample documents before running it.

See [docs/security.md](docs/security.md) for the Entra ID security model, ownership rules, upload limits, rate limiting, prompt/tool protections, and backend/frontend test commands.

## Chat API

- `POST /api/v1/conversations` creates a conversation.
- `GET /api/v1/conversations` lists conversations.
- `GET /api/v1/conversations/{id}` returns a conversation and message history.
- `DELETE /api/v1/conversations/{id}` deletes a conversation and its messages.
- `POST /api/v1/conversations/{id}/messages/stream` accepts `{ "content": "..." }` and returns an SSE stream.

The stream emits `delta`, `done`, and `error` events. Assistant messages persist model, token usage, and response latency.

## Document ingestion

Document uploads support PDF, DOCX, and TXT files. The synchronous ingestion flow uploads the original to Azure Blob Storage, extracts text, chunks it using `DOCUMENT_CHUNK_SIZE` and `DOCUMENT_CHUNK_OVERLAP`, generates embeddings with the configured Azure OpenAI embedding deployment, and indexes each chunk in Azure AI Search. Search records contain `document_id`, `chunk_id`, `content`, `filename`, `chunk_index`, and `embedding`.

Required Azure resources:

1. An Azure OpenAI resource with one chat deployment and one embedding deployment. `AZURE_OPENAI_EMBEDDING_DIMENSIONS` must match the deployed embedding model dimensions.
2. An Azure Storage account and Blob container. The app uses the connection string for simple local setup and stores originals under `{document_id}/{filename}`.
3. An Azure AI Search service. The app creates or updates the configured vector index automatically with HNSW vector search and indexes processed chunks.

Document endpoints:

- `POST /api/v1/documents` uploads and processes a PDF, DOCX, or TXT file.
- `GET /api/v1/documents` lists metadata and processing status.
- `DELETE /api/v1/documents/{id}` removes the database record, Blob object, and associated Search chunks.
- `POST /api/v1/documents/{id}/retry` retries a failed ingestion from its Blob object.

Sample documents are included in `docs/sample-documents/`: `enterprise-hr-leave-policy.txt` and `enterprise-it-access-policy.txt`. Upload them from the Documents page to validate grounded answers such as the vacation allowance or device incident reporting deadline.

## Knowledge Chat and RAG

Switch the Chat page to **Knowledge Chat** to use document-grounded retrieval. The settings panel supports configurable Top-K, keyword/vector/hybrid search, and optional Azure AI Search semantic ranking. Answers include expandable source excerpts and source filenames. If retrieval returns no supporting chunks, the assistant declines to answer rather than inventing information.

## Enterprise Assistant agents

The Agents page uses one Microsoft Foundry prompt agent with three backend-owned function tools: employee information, leave balance, and IT support ticket creation. Configure the Foundry endpoint and model deployment in `backend/.env`. Authentication uses Microsoft Entra ID: run `az login` locally and grant that identity access to the Foundry project, or provide `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, and `AZURE_CLIENT_SECRET` for a service principal. The complete configuration is listed in `backend/.env.example`; keep all Azure and database secrets out of the frontend env file.

IT ticket creation always pauses for explicit approval in the UI. Tool arguments are validated with Pydantic, tool calls and results are recorded in PostgreSQL, and ticket idempotency keys prevent duplicate ticket creation. Agent data is seeded by the latest Alembic migration with fictional employees `EMP-1001` through `EMP-1003`.

## Verification

With PostgreSQL and the backend running:

```bash
curl http://localhost:8000/api/v1/health
```

The response should report both the API and database as healthy. With Azure configured, open `/chat`, create a conversation, and send a message to verify the complete database → backend → Azure model → streamed frontend flow. Open `/documents`, upload a small TXT file, and verify it becomes `Completed` with a non-zero chunk count in Azure AI Search. Verify the frontend build with `cd frontend && npm run build`.

To stop PostgreSQL, run `docker compose down`. Use `docker compose down -v` only when intentionally removing the local database volume.

## Future scope

Evaluation remains a placeholder for a future phase. RAG/query orchestration and the single enterprise agent are implemented directly with Azure SDKs. Ingestion and agent tool execution remain synchronous and do not introduce Celery, Redis, workers, multi-agent orchestration, or extra infrastructure.
