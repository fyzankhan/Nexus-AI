from fastapi.testclient import TestClient

from app.core.security import UserContext, get_current_user
from app.db import get_db
from app.main import app


def test_conversations_are_isolated_by_owner(db_session):
    first_user = UserContext(oid="user-one", tenant_id="tenant", email="one@example.com", name="One", roles=frozenset({"Nexus.Employee"}))
    second_user = UserContext(oid="user-two", tenant_id="tenant", email="two@example.com", name="Two", roles=frozenset({"Nexus.Employee"}))
    current = {"user": first_user}
    app.dependency_overrides[get_db] = lambda: db_session
    app.dependency_overrides[get_current_user] = lambda: current["user"]
    try:
        client = TestClient(app)
        created = client.post("/api/v1/conversations", json={"title": "Private"})
        assert created.status_code == 201
        conversation_id = created.json()["id"]
        current["user"] = second_user
        assert client.get("/api/v1/conversations").json() == []
        assert client.get(f"/api/v1/conversations/{conversation_id}").status_code == 403
    finally:
        app.dependency_overrides.clear()

