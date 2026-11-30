"""HTTP contracts for scenarios, guesses, and calibration statistics."""

import pytest
from fastapi.testclient import TestClient

from backend import main
from backend.db import InMemoryStore
from tests.test_game import assert_valid_scenario


RIVER_HOLE = ["As", "Ks"]
RIVER_BOARD = ["Qs", "Js", "Ts", "2d", "3c"]


@pytest.fixture(autouse=True)
def isolated_store(monkeypatch):
    store = InMemoryStore()
    monkeypatch.setattr(main, "get_store", lambda: store, raising=False)
    return store


@pytest.fixture
def client():
    return TestClient(main.app)


def river_guess(guess, session_id="s1"):
    return {"session_id": session_id, "hole": RIVER_HOLE, "board": RIVER_BOARD, "guess": guess}


def test_scenario_endpoint_returns_two_valid_scenarios_without_answers(client):
    for _ in range(2):
        response = client.get("/api/scenario")

        assert response.status_code == 200
        assert_valid_scenario(response.json())


def test_river_nuts_guess_returns_exact_equity_and_saves(client, isolated_store):
    response = client.post("/api/guess", json=river_guess(0.7))

    assert response.status_code == 200
    result = response.json()
    assert set(result) == {"true_equity", "method", "error", "street", "saved"}
    assert result["true_equity"] == pytest.approx(1.0)
    assert result["method"] == "exact"
    assert result["error"] == pytest.approx(-0.3)
    assert result["street"] == "river"
    assert result["saved"] is True
    stored = isolated_store.list_guesses("s1")
    assert len(stored) == 1
    assert stored[0]["guess"] == pytest.approx(0.7)
    assert stored[0]["true_equity"] == pytest.approx(1.0)
    assert stored[0]["street"] == "river"
    assert stored[0]["method"] == "exact"


def test_turn_guess_uses_exact_equity(client):
    response = client.post(
        "/api/guess",
        json={"session_id": "turn", "hole": ["Ah", "Kh"],
              "board": ["Qh", "Jd", "2c", "7s"], "guess": 0.6},
    )

    assert response.status_code == 200
    result = response.json()
    assert result["method"] == "exact"
    assert result["street"] == "turn"
    assert result["error"] == pytest.approx(0.6 - result["true_equity"])
    assert result["saved"] is True


@pytest.mark.parametrize(
    "changes",
    [
        {"guess": 1.5},
        {"guess": -0.1},
        {"session_id": ""},
        {"session_id": "x" * 65},
        {"hole": ["Ax", "Ks"]},
        {"board": ["Qs", "Js"]},
    ],
    ids=["guess-above-one", "negative-guess", "empty-session", "long-session", "bad-card", "two-card-board"],
)
def test_invalid_guess_returns_400_with_readable_detail(client, changes):
    payload = river_guess(0.7)
    payload.update(changes)

    response = client.post("/api/guess", json=payload)

    assert response.status_code == 400
    assert isinstance(response.json()["detail"], str)
    assert response.json()["detail"].strip()


def test_empty_stats_have_null_means_and_five_empty_bins(client):
    response = client.get("/api/stats", params={"session_id": "empty"})

    assert response.status_code == 200
    result = response.json()
    assert set(result) == {
        "count", "mean_signed_error", "mean_abs_error", "mean_squared_error", "bins", "by_street"
    }
    assert result["count"] == 0
    assert result["mean_signed_error"] is None
    assert result["mean_abs_error"] is None
    assert result["mean_squared_error"] is None
    assert result["by_street"] == {}
    assert len(result["bins"]) == 5
    for index, bin_ in enumerate(result["bins"]):
        assert bin_["low"] == pytest.approx(index / 5)
        assert bin_["high"] == pytest.approx((index + 1) / 5)
        assert bin_["count"] == 0
        assert bin_["mean_guess"] is None
        assert bin_["mean_true"] is None
        assert bin_["enough"] is False


def test_stats_include_two_guesses_and_isolate_sessions(client):
    for guess in (0.7, 0.9):
        response = client.post("/api/guess", json=river_guess(guess, session_id="s2"))
        assert response.status_code == 200

    response = client.get("/api/stats", params={"session_id": "s2"})

    assert response.status_code == 200
    result = response.json()
    assert result["count"] == 2
    assert result["mean_signed_error"] == pytest.approx(-0.2)
    assert result["mean_abs_error"] == pytest.approx(0.2)
    assert result["mean_squared_error"] == pytest.approx(0.05)
    assert len(result["bins"]) == 5
    assert result["by_street"]["river"]["count"] == 2
    other = client.get("/api/stats", params={"session_id": "s3"})
    assert other.status_code == 200
    assert other.json()["count"] == 0


def test_stats_requires_session_id(client):
    response = client.get("/api/stats")

    assert response.status_code == 422


def test_guess_returns_unsaved_result_when_storage_fails(client, monkeypatch):
    class FailingStore:
        def add_guess(self, **fields):
            raise RuntimeError("database unavailable")

    monkeypatch.setattr(main, "get_store", lambda: FailingStore())

    response = client.post("/api/guess", json=river_guess(0.7))

    assert response.status_code == 200
    result = response.json()
    assert result["true_equity"] == pytest.approx(1.0)
    assert result["method"] == "exact"
    assert result["error"] == pytest.approx(-0.3)
    assert result["street"] == "river"
    assert result["saved"] is False


def test_stats_returns_503_when_storage_fails(client, monkeypatch):
    class FailingStore:
        def list_guesses(self, session_id):
            raise RuntimeError("database unavailable")

    monkeypatch.setattr(main, "get_store", lambda: FailingStore())

    response = client.get("/api/stats", params={"session_id": "s1"})

    assert response.status_code == 503
    assert isinstance(response.json()["detail"], str)
    assert response.json()["detail"].strip()


@pytest.mark.parametrize("board", [[], ["Qs", "Jd", "2c"]], ids=["preflop", "flop"])
def test_early_street_guess_uses_ten_thousand_trials_without_running_simulation(
    client, monkeypatch, board
):
    calls = []

    def fake_simulate(hole, community, n, seed=None):
        calls.append((hole, community, n))
        return (1, 0, 0)

    monkeypatch.setattr("backend.service.simulate", fake_simulate)
    response = client.post(
        "/api/guess",
        json={"session_id": "early", "hole": ["As", "Kh"], "board": board, "guess": 0.6},
    )

    assert response.status_code == 200
    assert calls == [(["As", "Kh"], board, 10_000)]
    assert response.json()["method"] == "monte_carlo"
    assert response.json()["street"] == ("preflop" if not board else "flop")
