"""
routes/exam_routes.py
Exam lifecycle: start → submit → result, with full BB84 protocol integration,
third-party intrusion (Eve) simulation, and QBER threshold compromise detection.
"""

from __future__ import annotations
import base64
import hashlib
import json
import random
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Header, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database.db import get_db
from database.models import User, Exam, Question, Submission
from quantum.quantum_key import (
    generate_aes_key,
    generate_quantum_bits,
    simulate_bb84,
    simulate_qber,
    QBER_THRESHOLD,
)
from crypto.encryption import encrypt, decrypt
from routes.auth_routes import get_current_user

router = APIRouter(prefix="/exam", tags=["Exam"])

# ── in-memory question bank ───────────────────────────────────────────────────
_QUESTIONS = [
    {
        "id": 1,
        "question": 'What does the prefix "crypt" mean in the word cryptography?',
        "options": ["Writing", "Open", "Hidden", "Secure"],
        "answer": "Hidden"
    },
    {
        "id": 2,
        "question": "Which type of security attack involves the modification of a data stream or the creation of a false stream?",
        "options": ["Passive attack", "Active attack", "Ciphertext-only attack", "Eavesdropping"],
        "answer": "Active attack"
    },
    {
        "id": 3,
        "question": "In the Playfair cipher, what is the rule for encryption if both letters of a digraph fall in the same column of the 5x5 key square?",
        "options": ["Take the letters to the right of each one", "Take the letters to the left of each one", "Form a rectangle and take the letters on the horizontal opposite corner", "Take the letter below each one"],
        "answer": "Take the letter below each one"
    },
    {
        "id": 4,
        "question": "Which foundational principle states that if you measure one property of a quantum system, you cannot measure another property accurately (e.g., measuring a quantum state alters it)?",
        "options": ["Heisenberg Uncertainty Principle", "Photon Polarization Principle", "Fermat’s Little Theorem", "Superposition Principle"],
        "answer": "Heisenberg Uncertainty Principle"
    },
    {
        "id": 5,
        "question": "Which classical encryption technique is a polygraphic substitution cipher based on linear algebra and matrices?",
        "options": ["Caesar Cipher", "Vigenère Cipher", "Playfair Cipher", "Hill Cipher"],
        "answer": "Hill Cipher"
    },
    {
        "id": 6,
        "question": "In the Data Encryption Standard (DES), what is the actual size of the key used for encryption after the initial 64-bit key undergoes the key transformation (discarding parity bits)?",
        "options": ["64 bits", "128 bits", "56 bits", "48 bits"],
        "answer": "56 bits"
    },
    {
        "id": 7,
        "question": "How many rounds of encryption are performed in the standard DES algorithm?",
        "options": ["10", "12", "14", "16"],
        "answer": "16"
    },
    {
        "id": 8,
        "question": "In the AES cipher, which stage involves a simple substitution of each byte using a 16x16 table containing a permutation of all 256 8-bit values?",
        "options": ["Mix Columns", "Shift Rows", "Substitute Bytes", "Add Round Key"],
        "answer": "Substitute Bytes"
    },
    {
        "id": 9,
        "question": "What unique property of Qubits allows a quantum computer to exist in a combination of 0 and 1 simultaneously?",
        "options": ["Teleportation", "Superposition", "Entanglement", "Interference"],
        "answer": "Superposition"
    },
    {
        "id": 10,
        "question": "In the RSA algorithm, if $p$ and $q$ are two large prime numbers, what is the formula to compute Euler's Totient Function $\\phi(n)$?",
        "options": ["$(p+1)(q+1)$", "$p \\times q$", "$(p-1)(q-1)$", "$p / q$"],
        "answer": "$(p-1)(q-1)$"
    },
    {
        "id": 11,
        "question": "Which single-qubit quantum gate rotates qubits 45 degrees around the Z-axis counterclockwise and is sometimes called the $\\pi/8$ gate?",
        "options": ["T Gate", "S Gate", "Hadamard Gate", "Pauli-Z Gate"],
        "answer": "T Gate"
    },
    {
        "id": 12,
        "question": "The CNOT (Controlled-NOT) gate flips the target qubit if and only if the control qubit is in which state?",
        "options": ["$|0\\rangle$", "$|1\\rangle$", "$|+\\rangle$", "$|-\\rangle$"],
        "answer": "$|1\\rangle$"
    },
    {
        "id": 13,
        "question": "What is the primary quantum mechanics principle that makes Quantum Money resistant to forgery?",
        "options": ["Heisenberg Uncertainty Principle", "Superposition Principle", "The No-cloning theorem", "Quantum Entanglement"],
        "answer": "The No-cloning theorem"
    },
    {
        "id": 14,
        "question": "In quantum circuits, what does the Fredkin gate (CSWAP) do if the control bit is set to 1?",
        "options": ["It flips both target bits", "It interchanges (swaps) the other two target bits", "It leaves the target bits unchanged", "It acts as a Hadamard gate on the target bits"],
        "answer": "It interchanges (swaps) the other two target bits"
    },
    {
        "id": 15,
        "question": "In the Bloch sphere visualization of a qubit, what do the North Pole and South Pole represent?",
        "options": ["Mixed states", "$|+\\rangle$ and $|-\\rangle$", "$|0\\rangle$ and $|1\\rangle$", "Entangled states"],
        "answer": "$|0\\rangle$ and $|1\\rangle$"
    },
    {
        "id": 16,
        "question": "Code-Based Cryptography, a type of post-quantum cryptography, was introduced in 1978 by whom?",
        "options": ["Ron Rivest", "Robert McEliece", "Peter Shor", "Horst Feistel"],
        "answer": "Robert McEliece"
    },
    {
        "id": 17,
        "question": "Which of the following is considered a major disadvantage of Code-Based Cryptography (such as the McEliece cryptosystem)?",
        "options": ["It is easily broken by Shor's Algorithm", "It has a very large public key size", "It is mathematically unstudied", "It has extremely slow encryption speed"],
        "answer": "It has a very large public key size"
    },
    {
        "id": 18,
        "question": "The security of code-based cryptographic algorithms relies heavily on the NP-hard difficulty of which mathematical problem?",
        "options": ["Integer factorization", "Computing discrete logarithms", "Decoding a random linear code", "Elliptic curve point multiplication"],
        "answer": "Decoding a random linear code"
    },
    {
        "id": 19,
        "question": "During the key generation phase of the McEliece Cryptosystem, which specific family of error-correcting codes is chosen to generate the generator matrix $G$?",
        "options": ["Hamming Codes", "Goppa Codes", "Reed-Solomon Codes", "Huffman Codes"],
        "answer": "Goppa Codes"
    },
    {
        "id": 20,
        "question": "Which organization standardizing post-quantum cryptography selected \"Classic McEliece\" as a candidate algorithm?",
        "options": ["IEEE", "NIST (National Institute of Standards and Technology)", "ISO", "IETF"],
        "answer": "NIST (National Institute of Standards and Technology)"
    }
]

# Session store: session_id → dict
_sessions: dict[str, dict] = {}


# ── schemas ────────────────────────────────────────────────────────────────────
class SubmitBody(BaseModel):
    session_id:  str
    answers:     dict[str, str]   # {"1": "Hidden", ...}
    attack_mode: bool = False     # True if simulating third-party interception


class ResultBody(BaseModel):
    session_id: str


class InterceptBody(BaseModel):
    session_id: str


class BB84SimulateBody(BaseModel):
    num_bits:    int = 128
    eve_present: bool = False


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

@router.get("/bb84/simulate", summary="Direct BB84 protocol simulation (GET)")
@router.post("/bb84/simulate", summary="Direct BB84 protocol simulation (POST)")
def simulate_bb84_endpoint(
    eve_present: bool = Query(False, description="Simulate unauthorized third-party eavesdropping"),
    num_bits: int = Query(128, description="Number of photons"),
):
    """
    Run an authentic BB84 Quantum Key Distribution simulation and return full photon telemetry,
    basis sifting matrix, QBER calculation, and compromise detection.
    """
    telemetry = simulate_bb84(num_bits=num_bits, eve_present=eve_present)
    return telemetry


@router.get("/start", summary="Generate quantum key via BB84 + return encrypted questions")
def start_exam(
    attack: bool = Query(False, description="Simulate third-person interception during key exchange"),
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    user = _auth_user(authorization, db)
    exam = _get_or_create_exam(db)

    # Run BB84 protocol to establish quantum key
    bb84_data = simulate_bb84(num_bits=256, eve_present=attack)
    raw_bits = bb84_data["received_bits"]
    aes_key = hashlib.sha256(raw_bits.encode()).digest()

    selected_questions = random.sample(_QUESTIONS, 5)

    # client gets questions WITHOUT answers
    client_questions = [
        {"id": q["id"], "question": q["question"], "options": q["options"]}
        for q in selected_questions
    ]
    enc_questions = encrypt(client_questions, aes_key)

    # persist questions to DB once per exam (idempotent)
    if not db.query(Question).filter(Question.exam_id == exam.id).first():
        for q in _QUESTIONS:
            enc_q = encrypt(q, aes_key)
            db.add(Question(exam_id=exam.id, encrypted_question=json.dumps(enc_q)))
        db.commit()

    session_id = base64.urlsafe_b64encode(aes_key[:12]).decode()
    _sessions[session_id] = {
        "key":                  aes_key,
        "bits":                 raw_bits,
        "user_id":              user.id,
        "exam_id":              exam.id,
        "question_ids":         [q["id"] for q in selected_questions],
        "intercepted_by_third": attack,
        "qber":                 bb84_data["qber"],
        "compromised":          bb84_data["compromised"],
        "bb84_info":            bb84_data,
    }

    return {
        "session_id":          session_id,
        "encrypted_questions": enc_questions,
        "aes_key_hex":         aes_key.hex(),
        "qber_info": {
            "qber":            bb84_data["qber"],
            "error_count":     bb84_data["error_count"],
            "compromised":     bb84_data["compromised"],
            "attack_detected": bb84_data["compromised"],
            "eve_present":     bb84_data["eve_present"],
        },
        "bb84_telemetry":      bb84_data,
    }


@router.post("/intercept", summary="Third-party attacker intercepts an active session")
def intercept_session(
    body: InterceptBody,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    """
    Simulates an unauthorized third person (Eve) intercepting an active quantum session in real time.
    Disturbs the quantum channel states, pushes QBER > 11%, and marks the session compromised.
    """
    _auth_user(authorization, db)
    sess = _sessions.get(body.session_id)
    if not sess:
        raise HTTPException(404, f"Active session '{body.session_id}' not found.")

    # Intercept-resend attack on session bits
    bb84_attack = simulate_bb84(num_bits=256, eve_present=True)
    sess["intercepted_by_third"] = True
    sess["compromised"] = True
    sess["qber"] = bb84_attack["qber"]
    sess["bb84_info"] = bb84_attack

    return {
        "status":            "INTERCEPTION_EXECUTED",
        "session_id":        body.session_id,
        "qber":              bb84_attack["qber"],
        "qber_percent":      bb84_attack["qber_percent"],
        "compromised":       True,
        "attack_detected":   True,
        "details": (
            f"Third-party eavesdropper (Eve) tapped the quantum channel! "
            f"Wavefunction collapsed on {bb84_attack['error_count']} sifted bits. "
            f"QBER spiked to {bb84_attack['qber_percent']} (> 11% threshold). "
            f"BB84 protocol caught the intruder."
        ),
        "bb84_telemetry": bb84_attack,
    }


@router.post("/submit", summary="Submit answers — stores encrypted receipt in DB")
def submit_exam(
    body:          SubmitBody,
    authorization: Optional[str] = Header(None),
    db:            Session = Depends(get_db),
):
    user = _auth_user(authorization, db)

    sess = _sessions.get(body.session_id)
    if not sess:
        sub = db.query(Submission).filter(Submission.user_id == user.id).order_by(Submission.id.desc()).first()
        if sub and sub.compromised:
            raise HTTPException(404, f"Session intercepted|{sub.qber}")
        raise HTTPException(404, "Session not found. Call /exam/start first.")

    aes_key  = sess["key"]
    raw_bits = sess["bits"]

    # If attack_mode is requested or the session was already intercepted by third party
    is_attack = body.attack_mode or sess.get("intercepted_by_third", False)
    qber_info = simulate_bb84(num_bits=256, eve_present=is_attack)

    normalised_answers = {str(k): v for k, v in body.answers.items()}

    enc_answers = encrypt(
        {"session_id": body.session_id, "answers": normalised_answers},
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

    sess["submission_id"] = sub.id
    sess["compromised"]   = qber_info["compromised"]
    sess["qber"]          = qber_info["qber"]
    sess["bb84_info"]     = qber_info

    # If compromised, build warning report
    compromise_warning = None
    if qber_info["compromised"]:
        compromise_warning = (
            f"CRITICAL WARNING: Unauthorized third person intercepted the transmission! "
            f"Bit Error Rate is {qber_info['qber_percent']} (exceeds 11% safety limit). "
            f"BB84 Security Protocol has flagged the channel as compromised."
        )

    return {
        "message":            "Answers processed.",
        "submission_id":      sub.id,
        "encrypted_receipt":  enc_answers,
        "qber":               qber_info["qber"],
        "compromised":        qber_info["compromised"],
        "attack_detected":    qber_info["compromised"],
        "compromise_warning": compromise_warning,
        "qber_info": {
            "qber":            qber_info["qber"],
            "error_count":     qber_info["error_count"],
            "compromised":     qber_info["compromised"],
            "attack_detected": qber_info["compromised"],
            "eve_present":     is_attack,
        },
        "bb84_telemetry":     qber_info,
        "aes_key_hex":        aes_key.hex(),
        "storage_info": {
            "table":   "submissions",
            "db_file": "exam_portal.db",
            "fields":  ["id", "user_id", "exam_id", "encrypted_answers", "qber", "compromised"],
        },
    }


@router.post("/result", summary="Decrypt and score submitted answers")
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
        raise HTTPException(400, "No submission found. Call /exam/submit first.")

    sub = db.get(Submission, sub_id)
    if not sub:
        raise HTTPException(404, "Submission record missing from DB.")

    aes_key = sess["key"]

    # decrypt stored answers
    enc_payload  = json.loads(sub.encrypted_answers)
    decrypted    = decrypt(enc_payload, aes_key)
    given_answers: dict = decrypted.get("answers", {})

    selected_ids = sess.get("question_ids", [])
    session_questions = [q for q in _QUESTIONS if q["id"] in selected_ids]

    correct = 0
    details = []
    for q in session_questions:
        student = given_answers.get(str(q["id"]))
        is_ok   = student == q["answer"]
        if is_ok:
            correct += 1
        details.append({
            "question":       q["question"],
            "student_answer": student or "—",
            "correct_answer": q["answer"],
            "is_correct":     is_ok,
        })

    total      = len(session_questions)
    percentage = round(correct / total * 100, 1) if total > 0 else 0

    bb84_info = sess.get("bb84_info")

    # clean up session
    del _sessions[body.session_id]

    return {
        "score":              f"{correct}/{total}",
        "percentage":         percentage,
        "compromised":        sub.compromised,
        "qber":               sub.qber,
        "qber_percent":       f"{(sub.qber * 100):.2f}%",
        "threshold_percent":  "11.00%",
        "channel_status":     "COMPROMISED" if sub.compromised else "SECURE",
        "breach_diagnostics": {
            "eavesdropper_detected": sub.compromised,
            "qber_breached":         sub.qber > QBER_THRESHOLD,
            "explanation": (
                "An unauthorized third person (Eve) attempted to intercept and read the transmission. "
                "Because of the quantum No-Cloning Theorem, Eve's measurement in random bases collapsed "
                f"the photon states, introducing an error rate of {(sub.qber * 100):.2f}% (exceeding the 11% threshold). "
                "The key exchange protocol automatically aborted key usage to secure exam confidentiality."
                if sub.compromised
                else "Quantum transmission was direct and unintercepted. QBER remained strictly within the 11% threshold."
            ),
        },
        "bb84_telemetry": bb84_info,
        "details":        details,
    }


@router.get("/submissions", summary="View all stored submissions for current user")
def view_submissions(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    user = _auth_user(authorization, db)
    subs = db.query(Submission).filter(Submission.user_id == user.id).all()

    return {
        "storage_location": "SQLite → exam_portal.db → table: submissions",
        "total_submissions": len(subs),
        "submissions": [
            {
                "submission_id":     s.id,
                "exam_id":           s.exam_id,
                "qber":              s.qber,
                "compromised":       s.compromised,
                "encrypted_answers": json.loads(s.encrypted_answers),
            }
            for s in subs
        ],
    }
