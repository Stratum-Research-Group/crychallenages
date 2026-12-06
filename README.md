<p align="center">
  <img src="assets/crymeariver_logo.jpg" alt="Crymeariver — Stratum Research Group" width="700" />
</p>

# Crymeariver

**Reproducible Cryptographic Weaknesses, High-Performance Kernels & Hardening Workbench**  
*Developed and maintained by **Stratum Research Group**.*

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![C++20](https://img.shields.io/badge/C%2B%2B-20%20%7C%20OpenMP-00599C.svg)](CRYPTO_KERNELS.md)
[![CUDA](https://img.shields.io/badge/CUDA-sm__120-76B900.svg)](https://developer.nvidia.com/cuda-toolkit)
[![Organization](https://img.shields.io/badge/Owner-Stratum%20Research%20Group-black.svg)](https://github.com/Stratum-Research-Group/crymeariver)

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

## Challenge Index (`C1`–`C23`)
| ID | Script | What It Demonstrates |
| :--- | :--- | :--- |
| `C1` | `c1_c2a_verify.py` | Verifies published RSA-896 factors ($p \cdot q = N$, 40-round Miller-Rabin) |
| `C2A` | `c1_c2a_verify.py` | Verifies published RSA-250 factors |
| `C2B` | `c2b_factoring_ladder.py` | Scaled Pollard-rho factoring ladder (35, 48, 60-bit) |
| `C3` | `c3_batch_gcd.py` | Batch GCD product/remainder tree on shared-prime corpus (`N=1k, 10k`) |
| `C4` | `c4_wiener_sweep.py` | Wiener small-$d$ continued-fraction sweep ($\delta = 0.20$–$0.40$) |
| `C5` | `c5_hnp_fpylll_grid.py` | `fpylll` LLL/BKZ-20 HNP grid on P-256 & P-384 + `b=0` control |
| `C6` | `c6_ecdsa_nonce_reuse.py` | Closed-form ECDSA nonce-reuse recovery (`1000/1000` on P-256 & P-384) |
| `C7` | `c7_coppersmith.sage` | SageMath `small_roots` partial-$p$ factoring (`45%`–`60%`) |
| `C8` | `c8_hastad_broadcast.py` | Hastad $e=3$ CRT broadcast (`200/200`) + RSA-OAEP control |
| `C9` | `c9_crt_fault.py` | Bellcore 2048-bit CRT fault (`1000/1000`) + verify-before-release control |
| `C10` | `c10_bleichenbacher.py` | Bleichenbacher 1998 PKCS#1 v1.5 padding oracle (1024-bit) |
| `C11` | `c11_ascad_pca.py` | Real `ASCAD.h5` 1st/2nd-order CPA + PCA-Template (`rank=3/256`) |
| `C12` | `c12_shor_and_resources.py` | Shor QFT simulator (`N=15, 21, 35`) + RSA-2048 resource estimate |
| `C13` | `c13_pqc_acvp.py` | FIPS 203 ML-KEM & FIPS 204 ML-DSA ACVP vector checks |
| `C14` | `c14_common_modulus.py` | RSA common-modulus Extended GCD (`200/200`) |
| `C15` | `c15_pohlig_hellman.py` | Pohlig-Hellman + BSGS discrete log on smooth-order group (`50/50`) |
| `C16` | `c16_invalid_curve_ecdh.py` | Invalid-curve ECDH attack (`10/10`) + validating-server control |
| `C17` | `c17_aes_gcm_nonce_reuse.py` | AES-GCM nonce-reuse GHASH key $H$ recovery & tag forgery |
| `C18` | `c18_cbc_padding_oracle.py` | AES-CBC PKCS#7 padding oracle (`10/10`) |
| `C19` | `c19_fermat_close_primes.py` | Fermat close-prime 2048-bit RSA factoring (`10/10`) |
| `C20` | `c20_franklin_reiter.py` | Franklin-Reiter $e=3$ related-message polynomial GCD (`50/50`) |
| `C21` | `c21_mt19937_clone.py` | MT19937 state cloning (`100/100` future outputs predicted) |
| `C22` | `c22_hash_length_extension.py` | SHA-256 length-extension forgery (`20/20`) + HMAC control |
| `C23` | `c23_e3_sig_forgery.py` | Bleichenbacher $e=3$ signature forgery (`20/20` lax, `0/20` strict) |
| `C24` | `c24_lwe_bkz_ladder.py` | LWE primal uSVP `fpylll` BKZ-20 ladder (`n=20, 30, 40`) + noise control |

## Documentation & Metadata
- [CRYPTO_KERNELS.md](CRYPTO_KERNELS.md) — C++20 & CUDA kernel architecture and benchmarks
- [P384_HNP_WEAKNESS.md](P384_HNP_WEAKNESS.md), [RSA_896_3K3_WEAKNESS.md](RSA_896_3K3_WEAKNESS.md), [RESIDUAL_ATTACKS_AND_SOLUTIONS.md](RESIDUAL_ATTACKS_AND_SOLUTIONS.md), [BYPASSING_EXPONENTIAL_SEARCH.md](BYPASSING_EXPONENTIAL_SEARCH.md)
- [CHANGELOG.md](CHANGELOG.md) | [SECURITY.md](SECURITY.md) | [CONTRIBUTING.md](CONTRIBUTING.md) | [CITATION.cff](CITATION.cff)
