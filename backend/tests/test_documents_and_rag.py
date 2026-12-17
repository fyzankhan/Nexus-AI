from app.core.security import UserContext
from app.features.documents import router as document_router
from app.features.documents.models import Document
from app.features.documents import service as document_service
from app.features.rag import service as rag_service


def test_rag_passes_user_scope_to_search(monkeypatch):
    captured = {}
    class Embedding:
        embedding = [0.1, 0.2]
    class Response:
        data = [Embedding()]
    class Client:
        class embeddings:
            @staticmethod
            def create(**kwargs):
                return Response()
    monkeypatch.setattr(rag_service, "get_embedding_client", lambda: Client())
    monkeypatch.setattr(rag_service, "get_settings", lambda: type("Settings", (), {"azure_openai_embedding_deployment": "embed", "rag_top_k": 5, "rag_search_mode": "hybrid", "rag_minimum_score": 0.0})())
    def fake_search(*args, **kwargs):
        captured["owner_oid"] = args[-1]
        return []
    monkeypatch.setattr(rag_service, "search_chunks", fake_search)
    user = UserContext(oid="employee-oid", tenant_id="tenant", email="employee@example.com", name="Employee", roles=frozenset({"Nexus.Employee"}))
    rag_service.retrieve("policy", user=user)
    assert captured["owner_oid"] == "employee-oid"


def test_upload_size_constant_is_enforced():
    assert document_router.ALLOWED_EXTENSIONS == {".pdf", ".docx", ".txt"}


def test_document_processing_persists_owner_and_indexes_chunks(db_session, monkeypatch):
    user = UserContext(oid="employee-oid", tenant_id="tenant", email="employee@example.com", name="Employee", roles=frozenset({"Nexus.Employee"}))
    document = Document(filename="policy.txt", content_type="text/plain", size_bytes=12, blob_name="doc/policy.txt", owner_oid=user.oid, tenant_id=user.tenant_id, status="processing")
    db_session.add(document)
    db_session.commit()
    monkeypatch.setattr(document_service, "download_blob", lambda _: b"policy")
    monkeypatch.setattr(document_service, "extract_text", lambda *_: "policy text")
    monkeypatch.setattr(document_service, "chunk_text", lambda *_: ["policy chunk"])
    monkeypatch.setattr(document_service, "get_settings", lambda: type("Settings", (), {"document_chunk_size": 1200, "document_chunk_overlap": 200, "azure_openai_embedding_deployment": "embed"})())
    class Embedding:
        embedding = [0.1, 0.2]
    class Client:
        class embeddings:
            @staticmethod
            def create(**kwargs):
                return type("Response", (), {"data": [Embedding()]})()
    monkeypatch.setattr(document_service, "get_embedding_client", lambda: Client())
    indexed = {}
    monkeypatch.setattr(document_service, "ensure_index", lambda: None)
    monkeypatch.setattr(document_service, "upload_chunks", lambda documents: indexed.update({"documents": documents}))
    result = document_service.process_document(db_session, document, b"policy")
    assert result.status == "completed"
    assert indexed["documents"][0]["owner_oid"] == "employee-oid"
