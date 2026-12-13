"""
main.py
Entry-point for the Quantum Secure Exam Portal.
Serves the modern frontend, handles SPA routing, and provides API endpoints
with authentic BB84 Quantum Key Distribution and eavesdropping simulation.

Run:
    python -m uvicorn main:app --reload
"""

from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from database.db     import engine, Base
from database.models import User, Exam, Question, Submission
from routes.auth_routes import router as auth_router
from routes.exam_routes import router as exam_router

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_FILE = BASE_DIR / "index.html"
ATTACKER_FILE = BASE_DIR / "attacker.html"

# create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title       = "Quantum Secure Exam Portal",
    description = (
        "Exam system utilizing BB84 Quantum Key Distribution (QKD), "
        "AES-256-CBC encryption, SQLite persistence, and real-time "
        "QBER eavesdropping detection (11% security threshold)."
    ),
    version = "2.5.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(exam_router)


def frontend_response() -> FileResponse:
    if not FRONTEND_FILE.is_file():
        raise HTTPException(status_code=500, detail=f"Frontend file not found at {FRONTEND_FILE}")
    return FileResponse(FRONTEND_FILE, media_type="text/html")


@app.get("/", include_in_schema=False)
def home():
    return frontend_response()


@app.get("/attacker", include_in_schema=False)
@app.get("/attacker.html", include_in_schema=False)
def attacker_terminal():
    if not ATTACKER_FILE.is_file():
        raise HTTPException(status_code=500, detail=f"Attacker terminal not found at {ATTACKER_FILE}")
    return FileResponse(ATTACKER_FILE, media_type="text/html")


@app.get("/dashboard", include_in_schema=False)
@app.get("/exam", include_in_schema=False)
@app.get("/results", include_in_schema=False)
@app.get("/bb84-lab", include_in_schema=False)
@app.get("/security-inspector", include_in_schema=False)
def frontend_routes():
    """SPA fallback routes."""
    return frontend_response()


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "service": "Quantum Secure Exam Portal v2.5", "protocol": "BB84-QKD"}
