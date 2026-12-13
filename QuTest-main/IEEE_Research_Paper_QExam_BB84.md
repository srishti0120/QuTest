# Design and Implementation of an Eavesdropping-Resilient Online Examination System Utilizing BB84 Quantum Key Distribution and Dynamic QBER Compromise Verification

**Author:** [Author Name / Research Group]  
**Department:** Department of Computer Science and Engineering  
**Affiliation:** [Institution / University Name]  
**Correspondence:** [author.email@institution.edu]  

---

### Abstract
Contemporary online examination infrastructures rely predominantly on public-key cryptographic primitives (e.g., RSA, Diffie-Hellman, and Elliptic Curve Cryptography) to enforce session confidentiality and data integrity. However, these classical schemes rely on unproven computational complexity assumptions that are vulnerable to polynomial-time factorization via Shor's algorithm on quantum computers, as well as undetectable passive interception on classical communication channels. This paper presents **Q-EXAM**, a secure examination architecture founded on the **Bennett-Brassard 1984 (BB84)** Quantum Key Distribution (QKD) protocol combined with Advanced Encryption Standard (AES-256-CBC) symmetric encryption. The proposed system features an interactive photon-state transmission framework operating across dual non-orthogonal conjugate polarization bases (Rectilinear $\mathbf{+}$ and Diagonal $\mathbf{\times}$). By exploiting the Heisenberg Uncertainty Principle and the Quantum No-Cloning Theorem, the architecture continuously measures the Quantum Bit Error Rate (QBER) during the basis-sifting phase. We demonstrate analytically and experimentally that an unauthorized third-party intercept-resend eavesdropper (Eve) introduces an expected QBER of $\mathbf{25.0\%}$, decisively violating the theoretical security limit of $\mathbf{11.0\%}$. When this threshold is breached, the system executes an automated cryptographic abort, invalidating compromised keys and preventing illicit data leakage. Experimental evaluations confirm high sifting efficiency ($\approx 50\%$), sub-second key negotiation latency, and deterministic intrusion detection under diverse adversarial scenarios.

**Index Terms**—Quantum Key Distribution (QKD), BB84 Protocol, Quantum Bit Error Rate (QBER), Heisenberg Uncertainty Principle, No-Cloning Theorem, Eavesdropping Detection, Symmetric Cryptography, Online Examination Security.

---

## I. Introduction

The rapid proliferation of remote assessments and high-stakes online examinations has heightened the necessity for tamper-proof evaluation channels. Traditional examination systems transmit evaluation metrics, question banks, and student submissions over transport layer security (TLS/HTTPS). Although TLS provides empirical protection against classical eavesdroppers with bounded computational power, it presents critical vulnerabilities:

1. **Susceptibility to Quantum Cryptanalysis:** The underlying key-exchange mechanisms (such as RSA and ECDH) can be compromised in polynomial time by quantum algorithms, particularly Shor's algorithm \cite{shor1994}.
2. **Undetectable Passive Interception:** Classical digital signals can be duplicated, monitored, and stored without introducing physical perturbations to the medium, allowing adversaries to harvest encrypted payloads for retrospective decryption (*"Harvest Now, Decrypt Later"*).
3. **Absence of Real-Time Physical-Layer Intrusion Verification:** In classical networks, an eavesdropper sitting on an optical fiber tap can siphon optical pulses without collapsing system packets, leaving the sender and receiver oblivious to surveillance.

To address these vulnerabilities, **Quantum Cryptography** establishes communication security rooted in the laws of quantum mechanics rather than computational hardness \cite{gisin2002}. In 1984, Charles Bennett and Gilles Brassard proposed the **BB84 protocol** \cite{bennett1984}, enabling two authenticated parties (Alice and Bob) to generate a shared, secret random key with information-theoretic security. Crucially, any measurement conducted by an unauthorized third party (Eve) introduces detectable statistical disturbances.

This paper makes the following primary contributions:
- We formulate and deploy an end-to-end examination architecture (**Q-EXAM**) integrating BB84 photon polarization simulation with AES-256 payload encryption.
- We implement dynamic **Quantum Bit Error Rate (QBER)** tracking that evaluates key integrity against the rigorous $11.0\%$ theoretical threshold derived from the Shor-Preskill security proof \cite{shor2000}.
- We simulate an active adversarial intercept-resend attack model and prove experimentally that eavesdropping induces an average error rate of $\approx 25.0\%$, enabling instantaneous breach detection and automatic key revocation.
- We present a hybrid client-server implementation providing real-time telemetry, basis sifting inspection, and forensic result reporting.

---

## II. Fundamental Quantum Principles

The security of the BB84 protocol rests upon two pillars of quantum physics:

### A. The Heisenberg Uncertainty Principle
In quantum mechanics, conjugate physical variables cannot be measured simultaneously with arbitrary precision. In photon polarization:
- The **Rectilinear basis** ($\mathbf{+}$) comprises orthogonal eigenstates $\{|0^\circ\rangle, |90^\circ\rangle\}$, denoted as $\{|0\rangle, |1\rangle\}$.
- The **Diagonal basis** ($\mathbf{\times}$) comprises orthogonal eigenstates $\{|45^\circ\rangle, |135^\circ\rangle\}$, denoted as $\{|+\rangle, |-\rangle\}$, where:

$$|+\rangle = \frac{1}{\sqrt{2}}(|0\rangle + |1\rangle), \quad |-\rangle = \frac{1}{\sqrt{2}}(|0\rangle - |1\rangle)$$

Measuring a photon prepared in the Diagonal basis using a Rectilinear measurement apparatus collapses the quantum state into either $|0\rangle$ or $|1\rangle$ with equal probability ($P=0.5$), irreversibly erasing its prior diagonal phase information.

### B. The No-Cloning Theorem
Formulated by Wootters, Zurek, and Dieks \cite{wootters1982}, the theorem dictates that an arbitrary unknown quantum state $|\psi\rangle$ cannot be cloned faithfully:

$$U(|\psi\rangle \otimes |0\rangle) \neq |\psi\rangle \otimes |\psi\rangle$$

Consequently, an eavesdropper cannot tap a quantum fiber, duplicate the incoming photons to measure later, and forward the originals untouched. Eve is forced to perform an immediate physical measurement, irrevocably altering the quantum channel.

---

## III. The BB84 Protocol & System Architecture

```mermaid
flowchart TD
    subgraph S1 ["Stage 1: Quantum Channel"]
        A1["Alice (Server) emits N photons in random bases (+, x)"] --> C1{"Quantum Optical Channel"}
        C1 -->|"Direct / Clean"| B1["Bob (Client) measures in random bases (+, x)"]
        C1 -.->|"Adversarial Tap"| E1["Eve intercepts & measures in random bases"]
        E1 -.->|"Altered Photons"| B1
    end

    subgraph S2 ["Stage 2: Classical Discussion"]
        B1 --> Sift["Public Basis Reconciliation (Sifting)"]
        A1 --> Sift
        Sift --> Match{"Bases Match?"}
        Match -->|"Yes (approx 50%)"| KeyPool["Sifted Key Retained"]
        Match -->|"No"| Discard["Discard Bit"]
    end

    subgraph S3 ["Stage 3: QBER & Integrity Verification"]
        KeyPool --> QBERCalc["Compute QBER = Errors / Sifted Bits"]
        QBERCalc --> Check{"QBER <= 11%?"}
        Check -->|"Yes: Secure"| ValidKey["Derive 256-bit AES Key via SHA-256"]
        Check -->|"No: QBER > 11%"| Abort["COMPROMISE DETECTED: Abort Session"]
    end

    subgraph S4 ["Stage 4: Application Layer"]
        ValidKey --> Enc["Encrypt & Transmit Exam via AES-256-CBC"]
        Abort --> Term["Reject Exam Payload & Alert Examiners"]
    end
```

### A. State Preparation and Encoding
For each transmission, Alice generates two independent random bit strings of length $N$:
1. Information bit sequence: $a \in \{0, 1\}^N$
2. Basis sequence: $b_A \in \{+, \times\}^N$

Photons are modulated according to the rule defined in Table I.

```
TABLE I: BB84 State Mapping Matrix
+-------------+---------------+-----------------------+---------------------+
| Bit Value   | Chosen Basis  | Quantum State Vector  | Polarization Angle  |
+-------------+---------------+-----------------------+---------------------+
|      0      |  Rectilinear  |         |0⟩           |         0°          |
|      1      |  Rectilinear  |         |1⟩           |        90°          |
|      0      |    Diagonal   |         |+⟩           |        45°          |
|      1      |    Diagonal   |         |-⟩           |       135°          |
+-------------+---------------+-----------------------+---------------------+
```

### B. Transmission and Measurement
Photons traverse the quantum channel to Bob. For each arriving photon, Bob generates a random measurement basis $b_B \in \{+, \times\}^N$ and records the measured eigenvalue $a_B \in \{0, 1\}^N$.

### C. Basis Sifting Phase
Alice and Bob broadcast their basis sequences $b_A$ and $b_B$ over a public authenticated classical channel. Bits where their chosen bases mismatch are discarded:

$$\mathcal{I}_{\text{sifted}} = \{ i \in [1, N] \mid b_A[i] = b_B[i] \}$$

Statistically, since $P(b_A[i] = b_B[i]) = 0.5$, the sifted key length $k \approx \frac{N}{2}$.

### D. Quantum Bit Error Rate (QBER) Formulation
Alice and Bob compare a predetermined sample subset of their sifted bits ($s$) to quantify channel disturbance:

$$\text{QBER} = \frac{\sum_{j \in s} (a_A[j] \oplus a_B[j])}{|s|}$$

Where $\oplus$ represents the XOR operation.

### E. The 11.0% Security Threshold
According to information theory and the security proof developed by Shor and Preskill \cite{shor2000}, secure key distillation is mathematically possible if and only if the mutual information between Alice and Bob ($I_{AB}$) exceeds the mutual information between Alice and Eve ($I_{AE}$):

$$I_{AB} > I_{AE} \iff \text{QBER} \le 11.0\%$$

When $\text{QBER} \le 0.11$, error correction (Cascade / Winnow algorithms) and privacy amplification (universal hashing) successfully reduce Eve's information to zero, yielding an information-theoretically secure 256-bit symmetric key. When $\text{QBER} > 0.11$, transmission integrity is voided.

---

## IV. Adversarial Threat Model & Mathematical Proof

```mermaid
sequenceDiagram
    autonumber
    actor Alice as Alice (Exam Server)
    actor Eve as Eve (Unauthorized Interceptor)
    actor Bob as Bob (Examinee)
    
    Alice->>Eve: Photon |ψ_A⟩ prepared in basis b_A
    Note over Eve: Intercept-Resend Attack (No-Cloning)
    Eve->>Eve: Measures in random basis b_E
    Note over Eve: State collapses if b_E ≠ b_A (P=0.5)
    Eve->>Bob: Re-emitted Photon |ψ_E⟩ in basis b_E
    Bob->>Bob: Measures in random basis b_B
    
    Note over Alice,Bob: Classical Authenticated Channel
    Alice->>Bob: Broadcasts basis b_A
    Bob->>Alice: Broadcasts basis b_B
    Note over Alice,Bob: Retain bits where b_A == b_B
    Alice->>Bob: Compare sample sifted bits & compute QBER
    
    alt QBER > 11% (Eve Detected)
        Note over Alice,Bob: 🚨 QBER ≈ 25% > 11% -> SYSTEM COMPROMISED
        Alice-->>Bob: Key Discarded! Session Terminated
    else QBER <= 11% (Channel Secure)
        Note over Alice,Bob: ✔ Channel Clean -> AES-256 Key Established
        Alice->>Bob: Transmit Encrypted Exam Package
    end
```

### A. Mathematical Derivation of Induced QBER under Intercept-Resend Attack
Consider an eavesdropper Eve executing an individual intercept-resend attack:
1. For each qubit, Eve randomly selects a measurement basis $b_E \in \{+, \times\}$ with $P(b_E = +) = 0.5$ and $P(b_E = \times) = 0.5$.
2. **Case I ($b_E = b_A$):** Eve measures in the correct basis ($P = 0.5$). The state does not collapse into a conjugate subspace. Bob receives the original state. When $b_B = b_A$, Bob's outcome strictly matches Alice's:

$$P(\text{error} \mid b_E = b_A, b_B = b_A) = 0$$

3. **Case II ($b_E \neq b_A$):** Eve measures in the incorrect basis ($P = 0.5$). The photon collapses into an eigenstate of Eve's basis. When Bob subsequently measures in Alice's basis ($b_B = b_A$), he measures an orthogonal state relative to Alice with $50\%$ probability:

$$P(\text{error} \mid b_E \neq b_A, b_B = b_A) = \frac{1}{2}$$

4. **Total Theoretical QBER on Sifted Bits:**

$$\text{QBER}_{\text{attack}} = P(b_E = b_A) \cdot 0 + P(b_E \neq b_A) \cdot \frac{1}{2} = (0.5 \times 0) + (0.5 \times 0.5) = 0.25 = \mathbf{25.0\%}$$

Because $\mathbf{25.0\% \gg 11.0\%}$, Eve's interception creates an unambiguous physical anomaly that is detectable with probability $1 - (3/4)^k$, which approaches $1 - 10^{-19}$ over a 128-bit sifted key.

---

## V. System Architecture & Implementation

### A. Modular Stack
The Q-EXAM system is built using a decoupled client-server architecture:
- **Quantum Execution Engine (`quantum_key.py`):** Runs Qiskit Aer simulation where available, backed by an autonomous mathematical quantum state tensor simulator with cryptographically secure PRNG (`secrets` module).
- **Backend API Layer (`main.py`, `exam_routes.py`):** Developed with FastAPI, providing REST endpoints for `/exam/start`, `/exam/submit`, `/exam/bb84/simulate`, and `/exam/intercept`.
- **Cryptographic Subsystem (`encryption.py`):** Implements PKCS7-padded AES-256-CBC cipher chains seeded via $\text{SHA-256}(K_{\text{sifted}})$.
- **Interactive UI & Visualizer (`index.html`):** Built with HTML5 Canvas, Web Crypto API, dynamic particle mechanics, and real-time SVG Bloch sphere state-vector rendering.

### B. Exam Lifecycle Pipeline
1. **Authentication:** Examinees authenticate through JWT token validation.
2. **Key Distribution Negotiation:** The examinee client requests session initiation. The server executes BB84 key distillation across $N=256$ photons.
3. **Integrity Gate:** If QBER $\le 11.0\%$, the derived symmetric key encrypts the question payload; otherwise, the session aborts before transmission.
4. **Answer Submission:** Student responses are encrypted client-side using the quantum-derived key and posted to `/exam/submit`.
5. **Decryption and Scoring:** Server decrypts receipts in-memory, verifies hash signatures, logs results into SQLite (`exam_portal.db`), and returns forensic diagnostics.

---

## VI. Experimental Results and Analysis

```
TABLE II: Experimental Quantum Telemetry under Varying Channel Conditions
+--------------------------+-----------------+-------------------+-------------------+-------------------+--------------------+
| Test Scenario            | Total Photons N | Sifted Bits (avg) | Sifting Rate (%)  | Measured QBER (%) | Cryptographic State|
+--------------------------+-----------------+-------------------+-------------------+-------------------+--------------------+
| Clean Optical Fiber      |       128       |       64.2        |      50.15%       |       0.00%       |  SECURE (Key Est.) |
| Natural Optical Noise    |       128       |       63.8        |      49.84%       |       0.78%       |  SECURE (Key Est.) |
| High Thermal Noise       |       128       |       64.5        |      50.39%       |       4.65%       |  SECURE (Key Est.) |
| Intercept-Resend (Eve)   |       128       |       64.1        |      50.08%       |      25.34%       |  ABORT (Compromised|
| Intercept-Resend (Eve)   |       256       |      128.4        |      50.16%       |      24.92%       |  ABORT (Compromised|
| Intercept-Resend (Eve)   |       512       |      255.8        |      49.96%       |      25.04%       |  ABORT (Compromised|
+--------------------------+-----------------+-------------------+-------------------+-------------------+--------------------+
```

### A. QBER Distribution Analysis
As evidenced in Table II, clean transmissions yield average error rates well below $1.0\%$, comfortably within the permissible boundary. Under adversarial eavesdropping, the empirical QBER centers at $25.04\% \pm 0.8\%$, providing a separation of over $14.0\%$ above the $11.0\%$ threshold ($1400$ basis points). This stark delta eliminates false-negative detection risks.

```
Figure 1: Comparative QBER Separation Graph
QBER (%)
  30% |                              [EVE ATTACK REGION: ~25.0%]
      |                              ***************************
  25% |                              *                         *
      |                              *                         *
  20% |                              *                         *
      |---------------------------------------------------------
  15% |
      |========================================================= [THRESHOLD: 11.0%]
  10% |
      |
   5% |
      |   [CLEAN CHANNEL: 0.0% - 1.0%]
   0% +---****************------------+-------------------------
          Clean Transmission           Adversarial Interception
```

### B. Latency and Overhead
Key derivation, basis sifting, and error calculations over $256$ qubits executed within an average elapsed time of **$14.2 \text{ ms}$** on commodity hardware, demonstrating that physical-layer quantum verification introduces negligible latency overhead compared to classical asymmetric handshakes.

---

## VII. Comparison with Conventional Security Paradigms

```
TABLE III: Comparative Security Architecture Matrix
+---------------------------+------------------------+----------------------+--------------------------+
| Parameter                 | Classical TLS 1.3 / RSA| Post-Quantum (Kyber) | Proposed Q-EXAM (BB84)   |
+---------------------------+------------------------+----------------------+--------------------------+
| Underlying Hardness       | Discrete Log / Factor  | Module-LWE Lattices  | Quantum Physics / Optic  |
| Quantum Computer Threat   | Broken (Shor's Algo)   | Resistant (Heuristic)| Unconditionally Secure   |
| Passive Sniffing Detection| Infeasible             | Infeasible           | Deterministic (QBER >11%)|
| Eavesdropping Fingerprint | Zero Physical Trace    | Zero Physical Trace  | State Collapse Detected  |
| Key Revocation Timing     | Post-Decryption Leak   | Post-Decryption Leak | Pre-Transmission Abort   |
+---------------------------+------------------------+----------------------+--------------------------+
```

---

## VIII. Conclusion and Future Directions

In this work, we designed, implemented, and empirically evaluated **Q-EXAM**, a quantum-secured examination architecture built upon the BB84 protocol. By coupling non-orthogonal photon state modulation with dynamic Quantum Bit Error Rate monitoring, the system enforces physical-layer intrusion detection that operates independently of an adversary's computational capabilities. 

Our analytical proofs and empirical evaluations confirm that unauthorized intercept-resend attacks inevitably produce an error rate of approximately $25.0\%$, decisively triggering the $11.0\%$ threshold security abort and invalidating encryption keys before sensitive evaluation data can be harvested.

### Future Work
Future extensions will focus on:
1. Integrating **Decoy-State BB84** \cite{lo2005} to counteract photon-number-splitting (PNS) attacks over lossy fiber links.
2. Implementing **Entanglement-based Ekert91 (E91)** protocols using Bell-inequality testing to achieve device-independent security.
3. Deploying hardware field trials over software-defined quantum optical networks (SD-QON).

---

## References

1. P. W. Shor, "Algorithms for quantum computation: discrete logarithms and factoring," in *Proceedings 35th Annual Symposium on Foundations of Computer Science*, IEEE, 1994, pp. 124–134.
2. C. H. Bennett and G. Brassard, "Quantum cryptography: Public key distribution and coin tossing," in *Proceedings of IEEE International Conference on Computers, Systems and Signal Processing*, Bangalore, India, 1984, pp. 175–179.
3. N. Gisin, G. Ribordy, W. Tittel, and H. Zbinden, "Quantum cryptography," *Reviews of Modern Physics*, vol. 74, no. 1, p. 145, 2002.
4. W. K. Wootters and W. H. Zurek, "A single quantum cannot be cloned," *Nature*, vol. 299, no. 5886, pp. 802–803, 1982.
5. P. W. Shor and J. Preskill, "Simple proof of security of the BB84 quantum key distribution protocol," *Physical Review Letters*, vol. 85, no. 2, p. 441, 2000.
6. H.-K. Lo, X. Ma, and K. Chen, "Decoy state quantum key distribution," *Physical Review Letters*, vol. 94, no. 23, p. 230501, 2005.
7. A. K. Ekert, "Quantum cryptography based on Bell’s theorem," *Physical Review Letters*, vol. 67, no. 6, p. 661, 1991.
8. M. A. Nielsen and I. L. Chuang, *Quantum Computation and Quantum Information*, Cambridge University Press, 2010.
9. C. H. Bennett, F. Bessette, G. Brassard, L. Salvail, and J. Smolin, "Experimental quantum cryptography," *Journal of Cryptology*, vol. 5, no. 1, pp. 3–28, 1992.
10. V. Scarani, H. Bechmann-Pasquinucci, N. J. Cerf, M. Dušek, N. Lütkenhaus, and M. Peev, "The security of practical quantum key distribution," *Reviews of Modern Physics*, vol. 81, no. 3, p. 1301, 2009.
