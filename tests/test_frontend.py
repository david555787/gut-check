from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_frontend_is_served_without_shadowing_api():
    page = client.get("/")
    assert page.status_code == 200
    assert "Gut Check — Poker Equity Lab" in page.text
    assert client.get("/app.js").status_code == 200
    assert client.get("/state.js").status_code == 200
    assert client.get("/style.css").status_code == 200
    assert client.get("/api/health").json() == {"status": "ok"}
