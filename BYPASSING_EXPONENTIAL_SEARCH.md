# Bending or Bypassing Exponential Search Spaces in Cryptanalysis

When a cryptosystem (RSA-3072, P-384) has no known polynomial-time classical break against ideal, full-entropy keys, cryptanalysis proceeds along three distinct paths:

## 1. Change the Computational Model (Quantum)
- **Mechanism:** Shor's algorithm uses the Quantum Fourier Transform (QFT) to find the order/period of elements in $(\mathbb{Z}/N\mathbb{Z})^\times$ (RSA) and $E(\mathbb{F}_p)$ (ECDSA/ECDH) in polynomial time. Implemented in [exponential_bypass_methods.py](exponential_bypass_methods.py) (`demo_shor`).
- **Defense:** Migrate to post-quantum standards: **ML-KEM** (FIPS 203), **ML-DSA** (FIPS 204), and **SLH-DSA** (FIPS 205).

## 2. Exploit Algebraic Structure (Sub-Exponential Sieves)
- **Mechanism:** The General Number Field Sieve (GNFS) maps integer factorization into smooth-number relations over algebraic number fields, bending $O(2^{n/2})$ brute force down to sub-exponential $L_N[1/3, c]$ (used to factor RSA-896 in September 2026). A Dixon/QS-style smooth-relation sieve over $\mathbb{F}_2$ is implemented in [exponential_bypass_methods.py](exponential_bypass_methods.py) (`demo_smooth_sieve`).
- **Defense:** Use $\ge$ 3072-bit RSA moduli (or ECC/PQC).

## 3. Manufacture a Short Target Vector via Side-Information
- **Mechanism:** Harvest side-channel leakage (timing, cache, power/EM traces via [pca_analysis.py](pca_analysis.py)), RNG bias ([p384_hnp_challenge.py](p384_hnp_challenge.py)), or CRT faults ([residual_attacks_and_solutions.py](residual_attacks_and_solutions.py)) to constrain the secret into a small interval, reducing an exponential search to a bounded-dimension Shortest Vector Problem (LLL/BKZ) or `gcd`.
- **Defense:** Constant-time arithmetic, RFC 6979 deterministic nonces, post-sign CRT verification, blinding, and OAEP/PSS padding.
