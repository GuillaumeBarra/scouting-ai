"""FastAPI application for scouting report generation."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from rag.generator import generate_report

app = FastAPI(title="Scouting AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/report/{player_name}")
def get_report(player_name: str) -> dict:
    try:
        return generate_report(player_name)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Report generation failed: {exc}",
        ) from exc
