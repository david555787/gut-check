from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_game_ui_is_served_without_shadowing_scenarios():
    page = client.get("/")
    assert page.status_code == 200
    assert "Guess game" in page.text

    script = client.get("/game.js")
    assert script.status_code == 200
    assert "javascript" in script.headers["content-type"]

    scenario = client.get("/api/scenario")
    assert scenario.status_code == 200
    assert len(scenario.json()["hole"]) == 2
