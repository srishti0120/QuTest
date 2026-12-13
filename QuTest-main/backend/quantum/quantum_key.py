"""
quantum/quantum_key.py
Authentic BB84 Quantum Key Distribution (QKD) protocol simulation,
Qiskit circuit execution, and QBER-based eavesdropping / compromise detection.
"""

from __future__ import annotations
import hashlib
import os
import random
import secrets
from typing import Any, Dict, List, Optional, Tuple

# Threshold for BB84 security — if QBER > 11%, the channel is considered compromised
# by an unauthorized third party (Eve) intercepting the transmission.
QBER_THRESHOLD = 0.11


# ── Quantum bit generation ───────────────────────────────────────────────────────

def _run_circuit(num_bits: int) -> str:
    """
    Attempt to run a true Qiskit Hadamard circuit to generate quantum bits.
    Falls back gracefully to high-entropy cryptographic randomness if Qiskit/Aer is unavailable.
    """
    try:
        from qiskit import QuantumCircuit
        from qiskit_aer import AerSimulator

        qc = QuantumCircuit(num_bits, num_bits)
        qc.h(range(num_bits))
        qc.measure(range(num_bits), range(num_bits))
        sim = AerSimulator()
        result = sim.run(qc, shots=1).result()
        return list(result.get_counts(qc).keys())[0]
    except Exception:
        # Cryptographic high-entropy fallback (simulating unbiased quantum measurement)
        return "".join(secrets.choice(["0", "1"]) for _ in range(num_bits))


def generate_quantum_bits(num_bits: int = 256) -> str:
    """Generate raw quantum bit string."""
    return _run_circuit(num_bits)


def generate_aes_key(num_bits: int = 256) -> bytes:
    """
    Derive a 256-bit (32-byte) AES key from quantum randomness using SHA-256.
    """
    raw = generate_quantum_bits(num_bits)
    return hashlib.sha256(raw.encode()).digest()


# ── Authentic BB84 Quantum Key Distribution Simulation ─────────────────────────

def simulate_bb84(
    num_bits: int = 128,
    eve_present: bool = False,
    noise_rate: float = 0.005,
    sample_size: int = 16,
) -> Dict[str, Any]:
    """
    Simulate the full BB84 Quantum Key Distribution protocol between Alice and Bob,
    with an optional unauthorized Third-Party Interceptor (Eve).

    Principles demonstrated:
    1. No-Cloning Theorem: Eve cannot copy quantum states without measuring them.
    2. Heisenberg Uncertainty Principle: Measuring in conjugate bases (+ vs ×) collapses the state.
    3. Intercept-Resend Attack:
       - Eve intercepts photons and measures in random bases.
       - 50% of the time Eve chooses the wrong basis, collapsing the state into her basis.
       - When Bob measures in Alice's original basis, Bob has a 50% chance of an error on those bits.
       - Expected QBER = 50% × 50% = 25.0% on sifted bits!
       - Since 25% > 11% (the BB84 threshold), Eve's unauthorized intrusion is caught with certainty!

    Parameters:
    -----------
    num_bits    : Number of raw photons Alice emits (default 128)
    eve_present : Whether an unauthorized third person (Eve) intercepts the channel
    noise_rate  : Natural channel noise (default 0.5%)
    sample_size : Number of individual photon steps to return for visual inspection

    Returns:
    --------
    Detailed BB84 telemetry dictionary with photon traces, sifting, QBER, and compromise status.
    """
    # Stage 1: Alice prepares bits and random bases
    # Bases: '+' (Rectilinear: |0⟩=0°, |1⟩=90°) and 'x' (Diagonal: |+⟩=45°, |-⟩=135°)
    alice_bits = [random.choice([0, 1]) for _ in range(num_bits)]
    alice_bases = [random.choice(["+", "x"]) for _ in range(num_bits)]

    def get_polarization(bit: int, basis: str) -> str:
        if basis == "+":
            return "0° (|0⟩)" if bit == 0 else "90° (|1⟩)"
        else:
            return "45° (|+⟩)" if bit == 0 else "135° (|-⟩)"

    # Stage 2: Quantum Channel Transmission (with optional Eve interception)
    eve_bases = []
    eve_bits = []
    photons_in_transit = []

    for i in range(num_bits):
        a_bit = alice_bits[i]
        a_basis = alice_bases[i]

        if eve_present:
            # Eve chooses an unauthorized measurement basis
            e_basis = random.choice(["+", "x"])
            eve_bases.append(e_basis)

            if e_basis == a_basis:
                # Eve measures in Alice's basis: correct measurement, no state disturbance
                e_bit = a_bit
                sent_basis = a_basis
                sent_bit = a_bit
            else:
                # Eve measures in wrong basis: Heisenberg collapse!
                # Result is randomly 0 or 1 with 50% probability
                e_bit = random.choice([0, 1])
                # Eve re-prepares photon in her basis and sends to Bob
                sent_basis = e_basis
                sent_bit = e_bit

            eve_bits.append(e_bit)
            photons_in_transit.append((sent_bit, sent_basis))
        else:
            photons_in_transit.append((a_bit, a_basis))

    # Stage 3: Bob's Measurement
    bob_bases = [random.choice(["+", "x"]) for _ in range(num_bits)]
    bob_bits = []

    for i in range(num_bits):
        incoming_bit, incoming_basis = photons_in_transit[i]
        b_basis = bob_bases[i]

        if b_basis == incoming_basis:
            # Bob measures in same basis as incoming photon:
            # Check for slight channel noise
            if random.random() < noise_rate:
                bob_bits.append(1 - incoming_bit)
            else:
                bob_bits.append(incoming_bit)
        else:
            # Bob measures in mismatched basis: 50% random outcome
            bob_bits.append(random.choice([0, 1]))

    # Stage 4: Sifting Phase (Alice and Bob announce bases publicly)
    sifted_indices = []
    alice_sifted = []
    bob_sifted = []
    bit_errors = 0

    for i in range(num_bits):
        if alice_bases[i] == bob_bases[i]:
            sifted_indices.append(i)
            a_val = alice_bits[i]
            b_val = bob_bits[i]
            alice_sifted.append(a_val)
            bob_sifted.append(b_val)
            if a_val != b_val:
                bit_errors += 1

    sifted_len = len(sifted_indices)
    qber = (bit_errors / sifted_len) if sifted_len > 0 else 0.0
    qber = round(qber, 4)
    compromised = qber > QBER_THRESHOLD

    # Generate sample photon table for UI visualization (first sample_size photons)
    photon_trace = []
    for i in range(min(sample_size, num_bits)):
        is_sifted = i in sifted_indices
        has_error = is_sifted and (alice_bits[i] != bob_bits[i])

        entry = {
            "index": i + 1,
            "alice_bit": alice_bits[i],
            "alice_basis": alice_bases[i],
            "polarization": get_polarization(alice_bits[i], alice_bases[i]),
            "bob_basis": bob_bases[i],
            "bob_bit": bob_bits[i],
            "bases_match": alice_bases[i] == bob_bases[i],
            "is_sifted": is_sifted,
            "bit_error": has_error,
        }

        if eve_present:
            entry["eve_basis"] = eve_bases[i]
            entry["eve_intercepted_bit"] = eve_bits[i]
            entry["eve_disturbed"] = eve_bases[i] != alice_bases[i]

        photon_trace.append(entry)

    # Key derivation
    raw_sifted_str = "".join(str(b) for b in alice_sifted)
    if not compromised and sifted_len >= 16:
        derived_key_hex = hashlib.sha256(raw_sifted_str.encode()).hexdigest()
        key_status = "SECURE_KEY_ESTABLISHED"
    else:
        derived_key_hex = None
        key_status = "KEY_ABORTED_DUE_TO_EAVESDROPPING" if compromised else "INSUFFICIENT_SIFTED_BITS"

    status_message = (
        f"🚨 UNAUTHORIZED THIRD-PERSON INTRUSION DETECTED! QBER is {(qber * 100):.2f}% "
        f"(Threshold: {QBER_THRESHOLD * 100:.1f}%). Quantum state collapse observed. Transmission compromised!"
        if compromised
        else f"✔ QUANTUM CHANNEL SECURE. QBER is {(qber * 100):.2f}% "
        f"(<= {QBER_THRESHOLD * 100:.1f}% threshold). Zero unauthorized eavesdropping detected."
    )

    return {
        "protocol": "BB84-QKD",
        "total_photons": num_bits,
        "eve_present": eve_present,
        "sifted_bits_count": sifted_len,
        "error_count": bit_errors,
        "qber": qber,
        "qber_percent": f"{(qber * 100):.2f}%",
        "threshold": QBER_THRESHOLD,
        "threshold_percent": f"{(QBER_THRESHOLD * 100):.1f}%",
        "compromised": compromised,
        "attack_detected": compromised,
        "status": "COMPROMISED" if compromised else "SECURE",
        "status_message": status_message,
        "aes_key_hex": derived_key_hex,
        "key_status": key_status,
        "photon_trace": photon_trace,
        "original_bits": "".join(str(b) for b in alice_bits[:64]),
        "received_bits": "".join(str(b) for b in bob_bits[:64]),
    }


# ── Backward-compatible helper ──────────────────────────────────────────────────

def simulate_qber(bit_string: str, attack: bool = False) -> dict:
    """
    Maintains backward compatibility with earlier code while leveraging BB84 simulation.
    """
    num_bits = max(len(bit_string), 64)
    bb84_res = simulate_bb84(num_bits=num_bits, eve_present=attack)

    return {
        "original_bits":   bit_string,
        "received_bits":   bb84_res["received_bits"],
        "error_count":     bb84_res["error_count"],
        "qber":            bb84_res["qber"],
        "compromised":     bb84_res["compromised"],
        "attack_detected": bb84_res["attack_detected"],
        "bb84_telemetry":  bb84_res,
    }
