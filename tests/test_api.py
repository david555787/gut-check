import pytest
from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_health_returns_ok():
    # A healthy application exposes the specified status at the health endpoint.
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_equity_returns_exact_result_for_river_nuts():
    # A spade royal in the hero's hand beats all 990 legal opponent hands on this river.
    response = client.post(
        "/api/equity",
        json={"hole": ["As", "Ks"], "board": ["Qs", "Js", "Ts", "2d", "3c"]},
    )

    assert response.status_code == 200
    assert response.json()["method"] == "exact"
    assert response.json()["equity"] == 1.0


def test_invalid_card_returns_400_with_readable_detail():
    # Ax has no legal suit, so card validation must surface a client error message.
    response = client.post("/api/equity", json={"hole": ["Ax", "Ah"], "board": []})

    assert response.status_code == 400
    assert isinstance(response.json()["detail"], str)
    assert response.json()["detail"].strip()


def test_duplicate_hole_and_board_card_returns_400():
    # As cannot be both a hole card and a community card in one deck.
    response = client.post(
        "/api/equity",
        json={"hole": ["As", "Ah"], "board": ["As", "Kd", "7c"]},
    )

    assert response.status_code == 400


@pytest.mark.parametrize("n", [0, 1_000_000], ids=["below-minimum", "above-maximum"])
def test_n_outside_api_limits_returns_400(n):
    # The API allows only 1 through 100,000 simulations.
    response = client.post("/api/equity", json={"hole": ["As", "Ah"], "n": n})

    assert response.status_code == 400


def test_two_card_board_returns_400():
    # A two-card community board is not a real Hold'em street.
    response = client.post(
        "/api/equity",
        json={"hole": ["As", "Ah"], "board": ["Kd", "7c"]},
    )

    assert response.status_code == 400


def test_missing_hole_returns_default_422():
    # Hole cards are required in the request body, so FastAPI rejects their absence.
    response = client.post("/api/equity", json={"board": []})

    assert response.status_code == 422
