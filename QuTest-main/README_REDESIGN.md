# Q-EXAM: Quantum Cryptography & BB84 Security System

## Overview of Enhancements

This update completely redesigns the user interface with vibrant, dynamic cyberpunk quantum aesthetics, integrates the authentic **BB84 Quantum Key Distribution (QKD)** protocol, and adds real-time **Third-Party Intrusion (Eve) Simulation** and **Compromise Detection** directly into the website.

---

### Key Features Implemented

1. **Vibrant, Dynamic & Colorful Backgrounds:**
   - Multi-layer **Quantum Aurora Mesh Gradients** (electric cyan, neon magenta, cyber purple, and emerald).
   - Real-time **HTML5 Canvas Particle System** simulating quantum qubits ($|0\rangle, |1\rangle, |+\rangle, |-\rangle$), wavefunctions ($\psi$), and entanglement paths that react dynamically.
   - Glassmorphic panels with frosted backdrop blurs and pulsating neon accent borders.
   - Dynamic UI state transitions: glowing emerald when the quantum channel is secure vs. glowing crimson red with alarm strobes when an unauthorized third person breaches the channel.

2. **Authentic BB84 Quantum Key Distribution (QKD) Protocol:**
   - **4-State Photon Polarization**: $|0\rangle$ (0°), $|1\rangle$ (90°) in Rectilinear ($+$) basis; $|+\rangle$ (45°), $|-\rangle$ (135°) in Diagonal ($\times$) basis.
   - **Basis Reconciliation & Sifting**: Alice and Bob publicly share bases; matching bases are sifted and retained, mismatched bases are discarded.
   - **Heisenberg Uncertainty Principle & No-Cloning Theorem**: Eve cannot copy photons without measuring them. Random basis measurements collapse the wavefunctions, producing an expected **25% Bit Error Rate (QBER)** on sifted bits.
   - **11.00% Security Threshold**: If QBER > 11.00%, the transmission is flagged as **SYSTEM COMPROMISED**, and quantum keys are immediately aborted to prevent data exposure.

3. **Active Third-Person Intrusion Simulation (Solving the Missing Compromise Case):**
   - **Interactive Eavesdropper Switch on Exam Screen**: Toggle third-party interception on or off in real time, or click *"Simulate Third-Party Intercept Now"*.
   - **Critical Intrusion Alert Banners**: Flashing warning banners displaying the exact QBER percentage, error count, and security verdict.
   - **Interactive BB84 Protocol Lab**: A dedicated tab visualizing Alice $\to$ Eve $\to$ Bob with a live photon inspector table showing Alice's bits, Eve's intercept bases, Bob's measurements, and highlighting disturbed bits in red.
   - **Intrusion Inspector Tab**: Side-by-side comparison of Clean Transmission ($\text{QBER} \approx 0.00\%$) vs. Unauthorized Interception ($\text{QBER} \approx 25.00\%$).
   - **Compromise Forensics on Results Screen**: Shows whether the exam answers were submitted over a secure or compromised channel, displaying the exact QBER and reason for key discard.
   - **Hybrid Execution Engine**: Works both with the FastAPI backend and directly in any browser (standalone client-side quantum simulation).

---

### How to Run

1. **Option A: Run with FastAPI Backend**
   ```bash
   cd backend
   python -m uvicorn main:app --reload
   ```
   Open your browser to: `http://127.0.0.1:8000/`

2. **Option B: Open Directly in Browser**
   Simply open `backend/index.html` in Chrome, Edge, or Firefox. The built-in quantum engine will handle authentication, exam flow, BB84 simulation, and intrusion testing with zero external dependencies!

3. **Attacker Terminal:**
   Access `attacker.html` via the top navigation tab or open `backend/attacker.html` directly.
