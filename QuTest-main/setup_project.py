"""
setup_project.py
Run this script ONCE to create the complete Quantum Secure Exam Portal backend.
Usage: python setup_project.py
"""

import os

# ── Directory structure ────────────────────────────────────────────────────────
BASE = "backend"
dirs = [BASE]
for d in dirs:
    os.makedirs(d, exist_ok=True)

# ── File contents ──────────────────────────────────────────────────────────────

QUANTUM_KEY_PY = '''\
"""
quantum_key.py
Generates a cryptographically-usable AES key from quantum random bits
produced by a Qiskit circuit running on the Aer simulator.
"""

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator          # new-style import (qiskit-aer >= 0.12)
import hashlib


def generate_quantum_bits(num_bits: int = 256) -> str:
    """
    Build a quantum circuit with `num_bits` qubits, apply Hadamard to each,
    measure all, and return the collapsed bit-string.

    Each qubit is prepared in |0>, pushed into superposition with H,
    then measured — giving a uniformly random 0 or 1.
    """
    qc = QuantumCircuit(num_bits, num_bits)
    qc.h(range(num_bits))          # superposition on every qubit
    qc.measure(range(num_bits), range(num_bits))

    simulator = AerSimulator()
    job = simulator.run(qc, shots=1)
    result = job.result()
    counts = result.get_counts(qc)

    # counts has exactly one key (shots=1): the measured bit-string
    bit_string = list(counts.keys())[0]
    return bit_string


def generate_aes_key(num_bits: int = 256) -> bytes:
    """
    Generate `num_bits` quantum random bits and derive a 256-bit AES key
    by hashing the bit-string with SHA-256.

    Returns 32 bytes suitable for AES-256.
    """
    raw_bits = generate_quantum_bits(num_bits)
    # SHA-256 of the raw bit string → deterministic 32-byte key
    aes_key = hashlib.sha256(raw_bits.encode()).digest()
    return aes_key
'''

ENCRYPTION_PY = '''\
"""
encryption.py
AES-256-CBC encryption / decryption helpers using PyCryptodome.
"""

import json
import base64

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes


def encrypt(data: dict | list | str, key: bytes) -> dict:
    """
    Encrypt arbitrary Python data (dict / list / str) with AES-256-CBC.

    Returns a JSON-serialisable dict containing:
      - ciphertext  : base64-encoded encrypted bytes
      - iv          : base64-encoded initialisation vector
    """
    plaintext = json.dumps(data).encode("utf-8")
    iv = get_random_bytes(16)                        # fresh IV every call
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(plaintext, AES.block_size))

    return {
        "ciphertext": base64.b64encode(ciphertext).decode("utf-8"),
        "iv": base64.b64encode(iv).decode("utf-8"),
    }


def decrypt(payload: dict, key: bytes) -> dict | list | str:
    """
    Decrypt a payload produced by `encrypt()`.

    `payload` must contain 'ciphertext' and 'iv' (both base64-encoded strings).
    Returns the original Python object.
    """
    ciphertext = base64.b64decode(payload["ciphertext"])
    iv = base64.b64decode(payload["iv"])
    cipher = AES.new(key, AES.MODE_CBC, iv)
    plaintext = unpad(cipher.decrypt(ciphertext), AES.block_size)
    return json.loads(plaintext.decode("utf-8"))
'''

MAIN_PY = '''\
"""
main.py
Quantum Secure Exam Portal — FastAPI backend

Run:
    python -m uvicorn main:app --reload
"""

from __future__ import annotations

import base64
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from quantum_key import generate_aes_key
from encryption import encrypt, decrypt

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Quantum Secure Exam Portal",
    description=(
        "Uses Qiskit quantum randomness (Hadamard + measurement) to derive "
        "an AES-256 key, then encrypts exam questions and student answers."
    ),
    version="1.0.0",
)

# ── In-memory question bank ───────────────────────────────────────────────────
QUESTIONS: list[dict[str, Any]] = [
    {
        "id": 1,
        "question": "What quantum gate puts a qubit into superposition?",
        "options": ["Pauli-X", "Hadamard", "CNOT", "Toffoli"],
    },
    {
        "id": 2,
        "question": "Which protocol is commonly used for Quantum Key Distribution (QKD)?",
        "options": ["RSA-2048", "BB84", "Diffie-Hellman", "AES-GCM"],
    },
    {
        "id": 3,
        "question": "What property of quantum mechanics prevents eavesdropping in QKD?",
        "options": [
            "Wave-particle duality",
            "Quantum tunnelling",
            "No-cloning theorem",
            "Heisenberg uncertainty principle",
        ],
    },
    {
        "id": 4,
        "question": "AES-256 uses how many rounds of encryption?",
        "options": ["10", "12", "14", "16"],
    },
    {
        "id": 5,
        "question": "Which simulation backend does Qiskit-Aer expose for local circuit execution?",
        "options": ["StatevectorBackend", "AerSimulator", "IBMQBackend", "BasicAer"],
    },
]

# Session store: maps session_id → AES key (bytes)
# In production, replace with a proper key-management store (Redis, Vault, etc.)
_sessions: dict[str, bytes] = {}


# ── Schemas ───────────────────────────────────────────────────────────────────
class SubmitAnswersRequest(BaseModel):
    session_id: str
    answers: dict[int, str]   # {question_id: chosen_option}


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/", summary="Health check")
def health_check() -> dict:
    return {"status": "ok", "service": "Quantum Secure Exam Portal"}


@app.get("/start_exam", summary="Generate quantum key and return encrypted questions")
def start_exam() -> dict:
    """
    1. Generate a 256-bit AES key derived from quantum random bits.
    2. Encrypt the question bank with that key (AES-256-CBC).
    3. Store the key server-side under a session_id.
    4. Return the session_id + encrypted payload to the client.

    The client must echo the session_id back when submitting answers.
    """
    # -- quantum key generation -------------------------------------------------
    aes_key: bytes = generate_aes_key(num_bits=256)

    # -- create a short session identifier from the key ------------------------
    session_id: str = base64.urlsafe_b64encode(aes_key[:12]).decode()
    _sessions[session_id] = aes_key

    # -- encrypt questions ------------------------------------------------------
    encrypted_questions = encrypt(QUESTIONS, aes_key)

    return {
        "session_id": session_id,
        "message": "Exam started. Decrypt the payload with your AES key.",
        "encrypted_questions": encrypted_questions,
        # expose the key in hex so the client can decrypt locally during testing
        # (in production you would use an asymmetric wrapping scheme)
        "aes_key_hex": aes_key.hex(),
    }


@app.post("/submit_answers", summary="Accept student answers and return encrypted receipt")
def submit_answers(body: SubmitAnswersRequest) -> dict:
    """
    1. Look up the AES key for the given session_id.
    2. Encrypt the submitted answers.
    3. Return the encrypted answers as a tamper-evident receipt.
    """
    aes_key = _sessions.get(body.session_id)
    if aes_key is None:
        raise HTTPException(
            status_code=404,
            detail=f"Session '{body.session_id}' not found. Call /start_exam first.",
        )

    encrypted_answers = encrypt(
        {"session_id": body.session_id, "answers": body.answers},
        aes_key,
    )

    # Clean up session after submission (single-use key)
    del _sessions[body.session_id]

    return {
        "message": "Answers received and encrypted successfully.",
        "encrypted_receipt": encrypted_answers,
        "aes_key_hex": aes_key.hex(),
    }
'''

REQUIREMENTS_TXT = """\
fastapi>=0.110.0
uvicorn[standard]>=0.29.0
qiskit>=1.0.0
qiskit-aer>=0.14.0
pycryptodome>=3.20.0
"""

# ── Write files ────────────────────────────────────────────────────────────────

files = {
    os.path.join(BASE, "quantum_key.py"): QUANTUM_KEY_PY,
    os.path.join(BASE, "encryption.py"): ENCRYPTION_PY,
    os.path.join(BASE, "main.py"): MAIN_PY,
    os.path.join(BASE, "requirements.txt"): REQUIREMENTS_TXT,
}

for path, content in files.items():
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  ✔  Created  {path}")

print("""
╔══════════════════════════════════════════════════════════╗
║   Quantum Secure Exam Portal — setup complete!          ║
╠══════════════════════════════════════════════════════════╣
║                                                          ║
║  Next steps:                                             ║
║                                                          ║
║  1. cd backend                                           ║
║  2. pip install -r requirements.txt                      ║
║  3. python -m uvicorn main:app --reload                  ║
║                                                          ║
║  Interactive docs → http://127.0.0.1:8000/docs           ║
║                                                          ║
║  Endpoints:                                              ║
║    GET  /              → health check                    ║
║    GET  /start_exam    → quantum key + encrypted Qs      ║
║    POST /submit_answers → encrypted answer receipt       ║
╚══════════════════════════════════════════════════════════╝
""")
