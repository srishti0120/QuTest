"""
setup_full_project.py
Run once to scaffold the complete Quantum Secure Exam Portal backend.
Usage:  python setup_full_project.py
"""

import os

# ── helpers ────────────────────────────────────────────────────────────────────
def write(path: str, content: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  ✔  {path}")

B = "backend"   # base dir

# ══════════════════════════════════════════════════════════════════════════════
# FILE CONTENTS
# ══════════════════════════════════════════════════════════════════════════════

# ── requirements.txt ──────────────────────────────────────────────────────────
REQUIREMENTS = """\
fastapi>=0.110.0
uvicorn[standard]>=0.29.0
sqlalchemy>=2.0.0
passlib[bcrypt]>=1.7.4
python-jose[cryptography]>=3.3.0
qiskit>=1.0.0
qiskit-aer>=0.14.0
pycryptodome>=3.20.0
python-multipart>=0.0.9
"""

# ── backend/__init__.py ────────────────────────────────────────────────────────
INIT = '# package marker\n'

# ── quantum/quantum_key.py ────────────────────────────────────────────────────
QUANTUM_KEY = '''\
"""
quantum/quantum_key.py
Quantum random-bit generation via Qiskit + Aer, plus QBER simulation.
"""

from __future__ import annotations
import hashlib
import random

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


# ── core quantum circuit ───────────────────────────────────────────────────────

def _run_circuit(num_bits: int) -> str:
    """Return a bit-string of length `num_bits` from a Hadamard circuit."""
    qc = QuantumCircuit(num_bits, num_bits)
    qc.h(range(num_bits))
    qc.measure(range(num_bits), range(num_bits))
    sim = AerSimulator()
    result = sim.run(qc, shots=1).result()
    return list(result.get_counts(qc).keys())[0]


def generate_quantum_bits(num_bits: int = 256) -> str:
    """Raw quantum bit-string."""
    return _run_circuit(num_bits)


def generate_aes_key(num_bits: int = 256) -> bytes:
    """
    Quantum bits → SHA-256 → 32-byte AES-256 key.
    `num_bits` controls the circuit width (more bits = higher entropy input).
    """
    raw = generate_quantum_bits(num_bits)
    return hashlib.sha256(raw.encode()).digest()


# ── QBER simulation ────────────────────────────────────────────────────────────

QBER_THRESHOLD = 0.11   # 11 % — typical BB84 security boundary


def simulate_qber(bit_string: str, attack: bool = False) -> dict:
    """
    Simulate a Quantum Bit Error Rate measurement.

    Parameters
    ----------
    bit_string : the raw quantum bit-string from the circuit
    attack     : if True, randomly flip ~15–25 % of bits to emulate
                 an intercept-resend eavesdropping attack

    Returns
    -------
    {
      "original_bits"  : str,
      "received_bits"  : str,
      "error_count"    : int,
      "qber"           : float,
      "compromised"    : bool,
      "attack_detected": bool,
    }
    """
    bits = list(bit_string)

    if attack:
        # Eve flips a random 15–25 % of bits
        flip_rate = random.uniform(0.15, 0.25)
        indices = random.sample(range(len(bits)), k=int(len(bits) * flip_rate))
        for i in indices:
            bits[i] = "1" if bits[i] == "0" else "0"

    received = "".join(bits)
    errors = sum(a != b for a, b in zip(bit_string, received))
    qber = errors / len(bit_string)
    compromised = qber > QBER_THRESHOLD

    return {
        "original_bits":   bit_string,
        "received_bits":   received,
        "error_count":     errors,
        "qber":            round(qber, 4),
        "compromised":     compromised,
        "attack_detected": compromised,
    }
'''

# ── crypto/encryption.py ──────────────────────────────────────────────────────
ENCRYPTION = '''\
"""
crypto/encryption.py
AES-256-CBC encrypt / decrypt helpers (PyCryptodome).
"""

from __future__ import annotations
import base64
import json

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad


def encrypt(data: dict | list | str, key: bytes) -> dict:
    """
    Encrypt any JSON-serialisable object.

    Returns {"ciphertext": <b64>, "iv": <b64>}
    """
    plaintext = json.dumps(data).encode("utf-8")
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ct = cipher.encrypt(pad(plaintext, AES.block_size))
    return {
        "ciphertext": base64.b64encode(ct).decode(),
        "iv":         base64.b64encode(iv).decode(),
    }


def decrypt(payload: dict, key: bytes) -> dict | list | str:
    """Inverse of `encrypt`."""
    ct = base64.b64decode(payload["ciphertext"])
    iv = base64.b64decode(payload["iv"])
    cipher = AES.new(key, AES.MODE_CBC, iv)
    plain = unpad(cipher.decrypt(ct), AES.block_size)
    return json.loads(plain.decode("utf-8"))
'''

# ── database/db.py ─────────────────────────────────────────────────────────────
DB = '''\
"""
database/db.py
SQLAlchemy engine + session factory + base declarative class.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DATABASE_URL = "sqlite:///./exam_portal.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # required for SQLite + FastAPI
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI dependency that yields a DB session and closes it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
'''

# ── database/models.py ─────────────────────────────────────────────────────────
MODELS = '''\
"""
database/models.py
SQLAlchemy ORM models.
"""

from __future__ import annotations
from sqlalchemy import Column, Integer, String, ForeignKey, Text, Float, Boolean
from sqlalchemy.orm import relationship
from .db import Base


class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True)
    username      = Column(String(80), unique=True, nullable=False, index=True)
    password_hash = Column(String(128), nullable=False)

    submissions   = relationship("Submission", back_populates="user")


class Exam(Base):
    __tablename__ = "exams"

    id        = Column(Integer, primary_key=True, index=True)
    title     = Column(String(200), nullable=False)
    duration  = Column(Integer, default=60)          # minutes

    questions   = relationship("Question",   back_populates="exam")
    submissions = relationship("Submission", back_populates="exam")


class Question(Base):
    __tablename__ = "questions"

    id                 = Column(Integer, primary_key=True, index=True)
    exam_id            = Column(Integer, ForeignKey("exams.id"), nullable=False)
    encrypted_question = Column(Text, nullable=False)   # JSON-encoded encrypt() payload

    exam = relationship("Exam", back_populates="questions")


class Submission(Base):
    __tablename__ = "submissions"

    id                = Column(Integer, primary_key=True, index=True)
    user_id           = Column(Integer, ForeignKey("users.id"),  nullable=False)
    exam_id           = Column(Integer, ForeignKey("exams.id"),  nullable=False)
    encrypted_answers = Column(Text,    nullable=False)
    qber              = Column(Float,   default=0.0)
    compromised       = Column(Boolean, default=False)

    user = relationship("User", back_populates="submissions")
    exam = relationship("Exam", back_populates="submissions")
'''

# ── routes/auth_routes.py ─────────────────────────────────────────────────────
AUTH_ROUTES = '''\
"""
routes/auth_routes.py
Registration + JWT login endpoints.
"""

from __future__ import annotations
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from passlib.context import CryptContext
from jose import jwt
from sqlalchemy.orm import Session

from database.db     import get_db
from database.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])

# ── config ─────────────────────────────────────────────────────────────────────
SECRET_KEY  = "CHANGE_ME_IN_PRODUCTION_USE_ENV_VAR"
ALGORITHM   = "HS256"
TOKEN_TTL   = 60   # minutes

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ── schemas ────────────────────────────────────────────────────────────────────
class UserCreate(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"


# ── helpers ────────────────────────────────────────────────────────────────────
def _hash(pw: str) -> str:
    return pwd_ctx.hash(pw)

def _verify(plain: str, hashed: str) -> bool:
    return pwd_ctx.verify(plain, hashed)

def _make_token(username: str) -> str:
    exp = datetime.utcnow() + timedelta(minutes=TOKEN_TTL)
    return jwt.encode({"sub": username, "exp": exp}, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    token: str,
    db:    Session = Depends(get_db),
) -> User:
    """Dependency — validate JWT and return the User row."""
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload  = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exc
    except Exception:
        raise credentials_exc

    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exc
    return user


# ── endpoints ──────────────────────────────────────────────────────────────────
@router.post("/register", status_code=201, summary="Register a new user")
def register(body: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == body.username).first():
        raise HTTPException(400, "Username already taken")
    user = User(username=body.username, password_hash=_hash(body.password))
    db.add(user)
    db.commit()
    return {"message": f"User '{body.username}' registered successfully"}


@router.post("/login", response_model=TokenResponse, summary="Login and receive JWT")
def login(body: UserCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == body.username).first()
    if not user or not _verify(body.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    return TokenResponse(access_token=_make_token(user.username))
'''

# ── routes/exam_routes.py ─────────────────────────────────────────────────────
EXAM_ROUTES = '''\
"""
routes/exam_routes.py
Exam lifecycle endpoints: start → submit → result.
"""

from __future__ import annotations
import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database.db       import get_db
from database.models   import User, Exam, Question, Submission
from quantum.quantum_key import generate_aes_key, generate_quantum_bits, simulate_qber
from crypto.encryption   import encrypt, decrypt
from routes.auth_routes  import get_current_user

router = APIRouter(prefix="/exam", tags=["Exam"])

# ── in-memory question bank ───────────────────────────────────────────────────
_QUESTIONS = [
    {
        "id": 1,
        "question": "Which quantum gate creates superposition?",
        "options": ["Pauli-X", "Hadamard", "CNOT", "Toffoli"],
        "answer": "Hadamard",
    },
    {
        "id": 2,
        "question": "Which protocol is the foundation of QKD?",
        "options": ["RSA-2048", "BB84", "Diffie-Hellman", "AES-GCM"],
        "answer": "BB84",
    },
    {
        "id": 3,
        "question": "What prevents cloning an unknown quantum state?",
        "options": [
            "Wave-particle duality",
            "Quantum tunnelling",
            "No-cloning theorem",
            "Superposition",
        ],
        "answer": "No-cloning theorem",
    },
    {
        "id": 4,
        "question": "AES-256 uses how many encryption rounds?",
        "options": ["10", "12", "14", "16"],
        "answer": "14",
    },
    {
        "id": 5,
        "question": "Which Qiskit-Aer class is used for local simulation?",
        "options": ["StatevectorBackend", "AerSimulator", "IBMQBackend", "BasicAer"],
        "answer": "AerSimulator",
    },
]

# session store: session_id → {"key": bytes, "bits": str, "user_id": int}
_sessions: dict[str, dict] = {}


# ── schemas ────────────────────────────────────────────────────────────────────
class SubmitBody(BaseModel):
    session_id:  str
    answers:     dict[int, str]          # {question_id: chosen_option}
    attack_mode: bool = False            # simulate eavesdropping


class ResultBody(BaseModel):
    session_id: str


# ── helpers ────────────────────────────────────────────────────────────────────
def _auth_user(authorization: Optional[str], db: Session) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing or malformed Authorization header")
    return get_current_user(authorization.split(" ", 1)[1], db)


def _get_or_create_exam(db: Session) -> Exam:
    exam = db.query(Exam).filter(Exam.title == "Quantum Cryptography 101").first()
    if not exam:
        exam = Exam(title="Quantum Cryptography 101", duration=30)
        db.add(exam)
        db.commit()
        db.refresh(exam)
    return exam


# ── endpoints ──────────────────────────────────────────────────────────────────
@router.get("/start", summary="Generate quantum key + return encrypted questions")
def start_exam(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    user = _auth_user(authorization, db)
    exam = _get_or_create_exam(db)

    # quantum key generation
    raw_bits  = generate_quantum_bits(256)
    aes_key   = __import__("hashlib").sha256(raw_bits.encode()).digest()

    # QBER baseline (no attack yet)
    qber_info = simulate_qber(raw_bits, attack=False)

    # encrypt questions (strip answers before sending to client)
    client_questions = [
        {"id": q["id"], "question": q["question"], "options": q["options"]}
        for q in _QUESTIONS
    ]
    enc_questions = encrypt(client_questions, aes_key)

    # persist questions to DB (idempotent)
    if not db.query(Question).filter(Question.exam_id == exam.id).first():
        for q in _QUESTIONS:
            enc_q = encrypt(q, aes_key)
            db.add(Question(exam_id=exam.id, encrypted_question=json.dumps(enc_q)))
        db.commit()

    import base64
    session_id = base64.urlsafe_b64encode(aes_key[:12]).decode()
    _sessions[session_id] = {"key": aes_key, "bits": raw_bits, "user_id": user.id, "exam_id": exam.id}

    return {
        "session_id":          session_id,
        "encrypted_questions": enc_questions,
        "aes_key_hex":         aes_key.hex(),   # expose for local testing only
        "qber_info":           qber_info,
    }


@router.post("/submit", summary="Submit answers — stores encrypted receipt in DB")
def submit_exam(
    body:          SubmitBody,
    authorization: Optional[str] = Header(None),
    db:            Session = Depends(get_db),
):
    _auth_user(authorization, db)

    sess = _sessions.get(body.session_id)
    if not sess:
        raise HTTPException(404, "Session not found. Call /exam/start first.")

    aes_key = sess["key"]
    raw_bits = sess["bits"]

    # QBER check — optionally simulate attack
    qber_info = simulate_qber(raw_bits, attack=body.attack_mode)

    enc_answers = encrypt(
        {"session_id": body.session_id, "answers": body.answers},
        aes_key,
    )

    sub = Submission(
        user_id           = sess["user_id"],
        exam_id           = sess["exam_id"],
        encrypted_answers = json.dumps(enc_answers),
        qber              = qber_info["qber"],
        compromised       = qber_info["compromised"],
    )
    db.add(sub)
    db.commit()
    db.refresh(sub)

    # keep session alive so /result can decrypt
    _sessions[body.session_id]["submission_id"] = sub.id

    return {
        "message":          "Answers stored successfully.",
        "submission_id":    sub.id,
        "encrypted_receipt": enc_answers,
        "qber_info":        qber_info,
        "aes_key_hex":      aes_key.hex(),
    }


@router.post("/result", summary="Decrypt and score the submitted answers")
def get_result(
    body:          ResultBody,
    authorization: Optional[str] = Header(None),
    db:            Session = Depends(get_db),
):
    _auth_user(authorization, db)

    sess = _sessions.get(body.session_id)
    if not sess:
        raise HTTPException(404, "Session not found.")

    sub_id = sess.get("submission_id")
    if not sub_id:
        raise HTTPException(400, "No submission found for this session. Call /exam/submit first.")

    sub = db.get(Submission, sub_id)
    if not sub:
        raise HTTPException(404, "Submission record missing from DB.")

    aes_key = sess["key"]

    # decrypt the stored answers
    enc_payload  = json.loads(sub.encrypted_answers)
    decrypted    = decrypt(enc_payload, aes_key)
    given_answers: dict = decrypted.get("answers", {})  # {str(id): option}

    # score
    correct = 0
    details = []
    for q in _QUESTIONS:
        qid     = str(q["id"])
        student = given_answers.get(qid) or given_answers.get(q["id"])
        is_ok   = student == q["answer"]
        if is_ok:
            correct += 1
        details.append({
            "question":        q["question"],
            "student_answer":  student,
            "correct_answer":  q["answer"],
            "is_correct":      is_ok,
        })

    del _sessions[body.session_id]   # clean up

    return {
        "score":       f"{correct}/{len(_QUESTIONS)}",
        "percentage":  round(correct / len(_QUESTIONS) * 100, 1),
        "compromised": sub.compromised,
        "qber":        sub.qber,
        "details":     details,
    }
'''

# ── main.py ───────────────────────────────────────────────────────────────────
MAIN = '''\
"""
main.py
Entry-point for the Quantum Secure Exam Portal.

Run:
    python -m uvicorn main:app --reload
"""

from fastapi import FastAPI
from database.db     import engine, Base
from database.models import User, Exam, Question, Submission   # register all models
from routes.auth_routes import router as auth_router
from routes.exam_routes import router as exam_router

# create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title       = "Quantum Secure Exam Portal",
    description = (
        "Production-grade exam backend using Qiskit quantum randomness, "
        "AES-256-CBC encryption, JWT authentication, SQLite persistence, "
        "and QBER-based eavesdropping detection."
    ),
    version = "2.0.0",
)

app.include_router(auth_router)
app.include_router(exam_router)


@app.get("/", tags=["Health"])
def health():
    return {"status": "ok", "service": "Quantum Secure Exam Portal v2"}
'''

# ══════════════════════════════════════════════════════════════════════════════
# WRITE ALL FILES
# ══════════════════════════════════════════════════════════════════════════════

print("\n📁  Creating project files …\n")

write(f"{B}/requirements.txt",                   REQUIREMENTS)
write(f"{B}/__init__.py",                         INIT)
write(f"{B}/main.py",                             MAIN)

write(f"{B}/quantum/__init__.py",                 INIT)
write(f"{B}/quantum/quantum_key.py",              QUANTUM_KEY)

write(f"{B}/crypto/__init__.py",                  INIT)
write(f"{B}/crypto/encryption.py",                ENCRYPTION)

write(f"{B}/database/__init__.py",                INIT)
write(f"{B}/database/db.py",                      DB)
write(f"{B}/database/models.py",                  MODELS)

write(f"{B}/routes/__init__.py",                  INIT)
write(f"{B}/routes/auth_routes.py",               AUTH_ROUTES)
write(f"{B}/routes/exam_routes.py",               EXAM_ROUTES)

print("""
╔══════════════════════════════════════════════════════════════════╗
║   Quantum Secure Exam Portal v2 — setup complete!               ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  Next steps:                                                     ║
║                                                                  ║
║    cd backend                                                    ║
║    pip install -r requirements.txt                               ║
║    python -m uvicorn main:app --reload                           ║
║                                                                  ║
║  Swagger UI  →  http://127.0.0.1:8000/docs                       ║
║                                                                  ║
║  Quickstart flow:                                                ║
║    POST /auth/register   body: {username, password}              ║
║    POST /auth/login      body: {username, password}              ║
║                          ← copy access_token                     ║
║    GET  /exam/start      header: Authorization: Bearer <token>   ║
║                          ← copy session_id + aes_key_hex         ║
║    POST /exam/submit     {session_id, answers, attack_mode}      ║
║    POST /exam/result     {session_id}                            ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
""")
