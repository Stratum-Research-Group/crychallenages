# Comprehensive Research, PCA & Benchmark Report (`crymeariver`)

## 1. Principal Component Analysis (PCA) & Side-Channel Evaluation
- **Synthetic PCA (`pca_analysis.py`):** Pure-Python covariance + Jacobi eigenvalue decomposition on `60` simulated 8-sample traces (`seed=42`). `PC1` explained variance ratio `0.6124` (`PC2`: `0.0868`), separating `bit=0` (`-1.1958`) from `bit=1` (`+1.1958`).
- **Real `ASCAD.h5` (`challenges/c11_ascad_pca.py`):** `10,000` `Profiling_traces` + `10,000` `Attack_traces` (`700` samples/trace, AES S-box byte `2`):
  - **1st-Order CPA (`2,000` traces):** `key_rank = 97/256` (first-order masking cancels single-sample HW correlation).
  - **10-Component PCA Class-Mean Template (`50 x 2,000` subsets):** `median_rank = 186.0/256`, **shuffled-label control:** `shuffled_ctrl = 144.5/256`. Both stay near random, proving no 1st-order class-mean leakage.

---

## 2. Complete Challenge Suite Results (`C1`–`C25`)

| ID | Challenge | Observed Result | Negative Control |
| :--- | :--- | :--- | :--- |
| `C1` | RSA-896 Published Factor Verification | `PASS` (896-bit, `p*q == N`, 40-round MR) | — |
| `C2A` | RSA-250 Published Factor Verification | `PASS` (829-bit, `p*q == N`, 40-round MR) | — |
| `C2B` | Scaled Pollard-Rho Factoring Ladder | 35-bit (`0.21 ms`), 48-bit (`0.46 ms`), 60-bit (`4.81 ms`) | — |
| `C3` | Batch GCD Product/Remainder Tree | `20/20` planted (`N=1k: 531.5 ms`, `N=10k: 51.4 s`) | `0` false positives |
| `C4` | Wiener Small-$d$ Sweep (1024-bit) | `delta=0.20`: `20/20`, `0.25`: `9/20` | `delta >= 0.28`: `0/20` |
| `C5` | `fpylll` LLL / BKZ-20 HNP Grid | P-256 `b=32..8`: `10/10`; P-384 `b=32..12` + `b=8` (BKZ-20): `10/10` | `b=0`: `0/10` |
| `C6` | ECDSA Nonce Reuse (P-256 & P-384) | `1000/1000` recovered per curve | Distinct $k$: `0/1000` |
| `C7` | Coppersmith Partial-$p$ (SageMath `beta=0.5`) | `55%`: `10/10`, `60%`: `10/10` | `45%`, `50%`: `0/10` |
| `C8` | Hastad $e=3$ Broadcast (2048-bit) | `200/200` recovered | RSA-OAEP: `0/200` |
| `C9` | Bellcore CRT Fault (2048-bit) | `1000/1000` recovered | Verify-before-release: `0/1000` |
| `C10` | Bleichenbacher PKCS#1 v1.5 Oracle (1024-bit) | `5/5` recovered (median `9,149` queries) | — |
| `C11` | Real `ASCAD.h5` CPA & PCA-Template | CPA `97/256`; PCA-Template `186.0/256` | Shuffled: `144.5/256` |
| `C12` | Shor QFT Sim + RSA-2048 Estimate | `N=15` (`7/20`), `21` (`6/20`), `35` (`7/20`); ~20M qubits, ~8h | — |
| `C13` | FIPS 203/204 ACVP Length Check | `75/75` ML-KEM & `75/75` ML-DSA lengths checked (local `a/`; skipped on clean clone) | — |
| `C14` | RSA Common Modulus (2048-bit) | `200/200` recovered | Distinct moduli: `0/200` |
| `C15` | Pohlig-Hellman Smooth-Order DL | `50/50` recovered | Safe prime: `0/50` |
| `C16` | Invalid-Curve ECDH | `10/10` recovered | Validating server: `0/10` |
| `C17` | AES-GCM Nonce-Reuse (Forbidden Attack) | GHASH $H$ recovered & tag forged (`6.4 ms`) | — |
| `C18` | AES-CBC PKCS#7 Padding Oracle | `10/10` recovered (`184.3 ms`) | — |
| `C19` | Fermat Close-Prime RSA (2048-bit) | `10/10` factored (`6.36 s`) | Random primes: `0/10` |
| `C20` | Franklin-Reiter Related-Message ($e=3$) | `50/50` recovered (`48.5 ms`) | Unrelated msgs: `0/50` |
| `C21` | MT19937 State Cloning | `100/100` future outputs predicted (`0.71 ms`) | — |
| `C22` | SHA-256 Length-Extension | `20/20` forged (`4.82 ms`) | HMAC-SHA256: `0/20` |
| `C23` | Bleichenbacher $e=3$ Sig Forgery | `20/20` lax verifier | Strict verifier: `0/20` |
| `C24` | LWE Primal uSVP `fpylll` BKZ-20 | `n=20, 30, 40`: `5/5` recovered | `sigma=200`: `0/5` |
| `C25` | SHA-1 Space Probes | Diff `1r=2.9/32`, `80r=80.4/160`; ANF `4r=8/8`; Grover `25` iters | — |

---

## 3. C++20 & CUDA Kernel Benchmarks (Ryzen 5 7600X + RTX 5060 Ti)
- **`crypto_kernels.cpp`:** `200,000` 64-bit CT `pow_mod` in `68.64 ms`; 1M-element OpenMP+SIMD sieve in `2.49–9.04 ms`.
- **`crymeariver_turbo_challenges.cu` (`sm_120`):** `1,048,576` 64-bit CT `pow_mod` in **`4.98 ms`** (~`210M ops/sec`); 60-bit parallel Pollard's rho in **`44.23 ms`**.
- **`nist_seed_bench.cu` / `crymeariver_turbo_sha1.cu` (`sm_120` + `LOP3.B32`):** `4,294,967,296` SHA-1 hashes in **`0.342–0.352 s`** (**`12.19–12.55 GH/s`**).
