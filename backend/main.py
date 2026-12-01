import math
import random

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.db import get_store
from backend.game import random_scenario, street_for_board
from backend.service import compute_equity
from backend.stats import (
    by_street,
    calibration_bins,
    mean_abs_error,
    mean_signed_error,
    mean_squared_error,
)


app = FastAPI(title="Gut Check")


class EquityRequest(BaseModel):
    hole: list[str]
    board: list[str] = Field(default_factory=list)
    n: int = 20_000
    seed: int | None = None


class GuessRequest(BaseModel):
    session_id: str
    hole: list[str]
    board: list[str] = Field(default_factory=list)
    guess: float


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/equity")
def equity(request: EquityRequest):
    if not 1 <= request.n <= 100_000:
        raise HTTPException(status_code=400, detail="n must be between 1 and 100000")

    try:
        return compute_equity(request.hole, request.board, request.n, request.seed)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.get("/api/scenario")
def scenario():
    """Deal a random spot without revealing its equity."""
    return random_scenario(random.Random())


@app.post("/api/guess")
def guess(request: GuessRequest):
    """Reveal equity for a guess and save it when storage is available."""
    try:
        if not request.session_id.strip() or len(request.session_id) > 64:
            raise ValueError("session_id must be 1 to 64 nonblank characters")
        if not math.isfinite(request.guess) or not 0 <= request.guess <= 1:
            raise ValueError("guess must be between 0 and 1")
        street = street_for_board(request.board)
        result = compute_equity(request.hole, request.board, n=10_000)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    try:
        get_store().add_guess(
            session_id=request.session_id,
            hole=" ".join(request.hole),
            board=" ".join(request.board),
            street=street,
            guess=request.guess,
            true_equity=result["equity"],
            method=result["method"],
        )
        saved = True
    except Exception:
        saved = False

    return {
        "true_equity": result["equity"],
        "method": result["method"],
        "error": request.guess - result["equity"],
        "street": street,
        "saved": saved,
    }


@app.get("/api/stats")
def stats(session_id: str):
    """Summarize the calibration history for one session."""
    try:
        rows = get_store().list_guesses(session_id)
    except Exception as error:
        raise HTTPException(
            status_code=503, detail="Statistics are temporarily unavailable."
        ) from error

    return {
        "count": len(rows),
        "mean_signed_error": mean_signed_error(rows) if rows else None,
        "mean_abs_error": mean_abs_error(rows) if rows else None,
        "mean_squared_error": mean_squared_error(rows) if rows else None,
        "bins": calibration_bins(rows),
        "by_street": by_street(rows),
    }


app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
