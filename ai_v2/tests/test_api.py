from fastapi.testclient import TestClient

from kibbly_ai.api.app import create_app


def test_health(settings, storage):
    client = TestClient(create_app(settings, storage))
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["storage"] == "local_json"
    assert body["llm"] == "ollama:gemma3:4b"


def test_dashboard_works_offline(settings, storage):
    """The /docs dashboard loads Swagger UI from the server itself, never from a CDN."""
    client = TestClient(create_app(settings, storage))
    page = client.get("/docs")
    assert page.status_code == 200
    assert "/static/swagger/swagger-ui-bundle.js" in page.text
    assert "cdn.jsdelivr.net" not in page.text
    for name in ("swagger-ui-bundle.js", "swagger-ui.css"):
        assert client.get(f"/static/swagger/{name}").status_code == 200
