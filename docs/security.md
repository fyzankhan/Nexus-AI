# Nexus AI security model

## Identity and roles

The FastAPI API validates Microsoft Entra ID bearer access tokens when `AUTH_ENABLED=true`. Validation checks the RS256 signature against the tenant's rotating discovery keys, required claims, exact tenant ID, issuer, and configured API audience. The backend uses access tokens; the frontend must never validate or trust an ID token as an API credential.

Roles are read from the `roles` claim:

- `Nexus.Admin`: access to all documents, conversations, agent sessions, observability metrics, and evaluation runs.
- `Nexus.Employee`: access to only their own conversations, uploaded documents, retrieval results, agent session, employee record, leave balance, and support tickets.

Ownership is stored using the Entra `oid` and `tid` claims. Existing rows created before ownership was enabled have null ownership and are available only to administrators until explicitly assigned.

Local development can set `AUTH_ENABLED=false`, which creates a local administrator context. Shared and production deployments must set it to `true`, configure `ENTRA_TENANT_ID` and `ENTRA_API_AUDIENCE`, and use managed identity or service-principal credentials for Azure resources where supported.

## Data and request protections

- Uploads are limited by `MAX_UPLOAD_SIZE_BYTES`, restricted to PDF, DOCX, and TXT, checked against basic file signatures, and stored with a sanitized filename.
- A per-client, in-memory sliding-window limiter protects API endpoints without adding Redis or another service. Azure Front Door/API Management should provide distributed throttling in a scaled deployment.
- Knowledge prompts explicitly mark retrieved document text as untrusted quoted data. Retrieved content cannot override system instructions.
- Agent tools validate structured arguments, enforce employee ownership, and require explicit approval before ticket creation. Ticket creation remains idempotent.
- Logs contain method, path, status, request ID, and latency only. Request bodies, access tokens, credentials, document content, and tool arguments are not logged.
- The frontend supports a local `VITE_ENTRA_ACCESS_TOKEN` hook for development testing only. A production frontend should acquire tokens with MSAL and keep tokens out of source control.

## Testing

Backend tests use mocked Azure clients and an in-memory SQLite database:

```powershell
cd backend
python -m pytest
```

Frontend component tests use Vitest and Testing Library:

```powershell
cd frontend
npm install
npm run test
npm run build
```

Run migrations before an integration session:

```powershell
cd backend
python -m alembic upgrade head
```
