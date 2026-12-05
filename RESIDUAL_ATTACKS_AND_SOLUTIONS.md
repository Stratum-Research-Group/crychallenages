# Residual Cryptographic Attacks & Solutions (Post-Remediation Hardening)

Even after applying primary remediations (RSA-3072, $e = 65537$, CSPRNG primes, RFC 6979 deterministic nonces, constant-time scalar multiplication), implementation- and protocol-layer weaknesses remain. [residual_attacks_and_solutions.py](file:///home/akarta/Projects/0.WiP/other/residual_attacks_and_solutions.py) demonstrates and verifies three of them:

---

## 1. RSA-3072 CRT Fault Injection (Bellcore Attack)

- **Weakness:** During RSA-CRT signing, a single transient hardware/voltage/clock fault in $s_p$ leaves $s_{\text{fault}} \equiv s_q \pmod q$ intact while corrupting $s_{\text{fault}} \not\equiv s_p \pmod p$. Computing $\gcd(s_{\text{fault}}^e - m, N)$ recovers the 1536-bit prime $q$ in `0.259 ms`.
- **Solution:** Perform **post-sign verification** (`pow(s, e, N) == m`) before releasing any RSA-CRT signature, and use base/exponent blinding.

---

## 2. RSA Padding-Oracle Attacks (PKCS#1 v1.5 vs. RSA-OAEP)

- **Weakness:** Textbook RSA and PKCS#1 v1.5 encryption leak padding validity, enabling Bleichenbacher adaptive chosen-ciphertext attacks without factoring $N$.
- **Solution:** Use **RSA-OAEP** (encryption) and **RSA-PSS** (signatures), which reject malformed or tampered ciphertexts uniformly (`ValueError`).

---

## 3. P-384 ECDSA Signature Malleability

- **Weakness:** For any valid ECDSA signature $(r, s)$, the pair $(r, n - s)$ is also a valid signature for the same message and key, enabling transaction/message-ID malleability.
- **Solution:** Enforce **low-$s$ canonicalization** ($s \le n / 2$) during signing and verification.

---

## 4. Quantum Threat ("Harvest Now, Decrypt Later")

- **Weakness:** Shor's algorithm breaks both RSA-3072 and P-384 in polynomial time on a cryptanalytically relevant quantum computer.
- **Solution:** Hybridize or migrate long-lived confidentiality and authentication to **ML-KEM** (FIPS 203) and **ML-DSA** / **SLH-DSA** (FIPS 204 / 205).
