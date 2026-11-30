from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.service import compute_equity


app = FastAPI(title="Gut Check")


class EquityRequest(BaseModel):
    hole: list[str]
    board: list[str] = Field(default_factory=list)
    n: int = 20_000
    seed: int | None = None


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


app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
