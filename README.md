# Cry Me a River

By **Nicholas Charles Mynhardt** (Stratum Research Group).

## About, Scope & Purpose
**Cry Me a River** is an open-source cryptographic research and educational repository demonstrating:
- **Reproducible Cryptographic Weaknesses:** Lattice-based ECDSA Hidden Number Problem (`P-256`, `P-384`), RSA small-$d$ (Wiener), Hastad $e=3$ broadcast, Bleichenbacher padding oracle, Bellcore CRT fault injection, batch GCD on shared primes, and Coppersmith partial-$p$ factoring.
- **High-Performance Kernels:** Standalone C++20 (`__uint128_t` Montgomery CIOS, OpenMP+SIMD line-sieving, P-384 Jacobian arithmetic) and CUDA (`batch_modexp.cu`) kernels with Python `ctypes` bindings.
- **Hardening & Mitigations:** RFC 6979 deterministic nonces, post-sign CRT verification, RSA-OAEP, low-$s$ canonicalization, and FIPS 203/204/205 PQC reference checks.

*Scope:* All targets are published historical factorizations (RSA-896, RSA-250) or locally generated seeded keys/oracles. None of the demos break properly generated, full-entropy RSA-3072 or P-384 keys.

Requires **Python 3.10+**, `g++` (C++20 + OpenMP), and optionally CUDA `nvcc` and `sagemath`.

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Proper Challenges Suite
Run all proper challenges (`C1`–`C13`) and regenerate [RESULTS.md](RESULTS.md):
```bash
python3 challenges/run_all.py
```

- **Challenges (`challenges/`):** `run_all.py` runs `C1`, `C2A`, `C2B`, `C4`, `C5`, `C6`, `C7` (if `sage` installed), `C8`, `C9`, `C12`, and `C13` (if `a/` vectors present). `C3`, `C10`, and `C11` are standalone scripts.
- **PQC & Side-Channel (`pqc_and_formal/`):** `mlkem_keycheck.py`, `slh_dsa_ref.py`, and `test_sidechannels.py`.

## Scripts & Kernels
- **P-384 ECDSA HNP (Biased Nonce) Demo:** `python3 p384_hnp_challenge.py` — see [P384_HNP_WEAKNESS.md](P384_HNP_WEAKNESS.md)
- **RSA-896 & RSA-3072 Demos:** `python3 rsa896_3k3_challenges.py` — see [RSA_896_3K3_WEAKNESS.md](RSA_896_3K3_WEAKNESS.md)
- **Residual Attacks & Hardening:** `python3 residual_attacks_and_solutions.py` — see [RESIDUAL_ATTACKS_AND_SOLUTIONS.md](RESIDUAL_ATTACKS_AND_SOLUTIONS.md)
- **Synthetic / Simulated PCA Side-Channel Demo:** `python3 pca_analysis.py`
- **Toy-Size Exponential-Bypass Methods (Shor QFT `N=15` & 35-bit Sieve):** `python3 exponential_bypass_methods.py` — see [BYPASSING_EXPONENTIAL_SEARCH.md](BYPASSING_EXPONENTIAL_SEARCH.md)
- **C++20 ModExp, Line-Sieve & RSA Decrypt Kernels:** `make all && ./crypto_kernels` (also builds `libcrypto_kernels.so`) — see [CRYPTO_KERNELS.md](CRYPTO_KERNELS.md)
- **CUDA Batch ModExp (RTX 5060 Ti):** `/opt/cuda/bin/nvcc -O3 batch_modexp.cu -o batch_modexp && ./batch_modexp`

## Observed Benchmarks (Ryzen 5 7600X + RTX 5060 Ti)
| Component | Workload | Time |
| :--- | :--- | :--- |
| `crypto_kernels.cpp` | `bucketed_sieve_omp` (1M elements, 95 primes) | `2.49 ms` |
| `batch_modexp.cu` | `1,048,576 x 64-bit` CT `pow_mod` (RTX 5060 Ti) | `146.95 ms` |
| `p384_hnp_challenge.py` | 22x22 Decimal-GSO LLL (32-bit MSB bias) | `~80–95 s per recovery` |
| `rsa896_3k3_challenges.py` | RSA-3072 keygen / shared-prime `gcd` / Wiener | `5–110+ s (random)` / `0.0145 ms` / `0.12 ms` |
| `exponential_bypass_methods.py` | Shor QFT (`N=15`) / Smooth-Relation Sieve (35-bit) | `3.27 ms` / `49.68 ms` |

## Claims vs. Evidence
| Item | Claim | Evidence / Scope |
| :--- | :--- | :--- |
| `C1` (RSA-896), `C2A` (RSA-250) | Published factor verification | Checks `p*q == N` + 40-round Miller-Rabin (not a factoring run) |
| `C2B`, `C3`, `C4`, `C5`, `C6`, `C7`, `C8`, `C9`, `C10`, `C12` | Seeded local challenges | Reproducible local keys/faults/oracles; see [RESULTS.md](RESULTS.md) |
| `C13` (ML-KEM / ML-DSA) | ACVP vector length check | Checks `ek/dk/pk/sk` byte lengths & `tcId` against `a/` |
| `C11` (ASCAD) | Real-trace first-order CPA | Runs on `data/ASCAD.h5` (`h5py` + `numpy`); masked traces stay near random rank |

## Documentation & Metadata
- [CRYPTO_KERNELS.md](CRYPTO_KERNELS.md) — C++20 & CUDA kernel architecture and benchmarks
- [P384_HNP_WEAKNESS.md](P384_HNP_WEAKNESS.md), [RSA_896_3K3_WEAKNESS.md](RSA_896_3K3_WEAKNESS.md), [RESIDUAL_ATTACKS_AND_SOLUTIONS.md](RESIDUAL_ATTACKS_AND_SOLUTIONS.md), [BYPASSING_EXPONENTIAL_SEARCH.md](BYPASSING_EXPONENTIAL_SEARCH.md)
- [CHANGELOG.md](CHANGELOG.md) | [SECURITY.md](SECURITY.md) | [CONTRIBUTING.md](CONTRIBUTING.md) | [CITATION.cff](CITATION.cff)
