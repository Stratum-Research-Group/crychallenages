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

**Crymeariver** (*Cry Me a River*) is an open-source cryptographic research, attack-reproduction, and hardening workbench created by **Nicholas Charles Mynhardt** (**Stratum Research Group**). It pairs reproducible implementations of classical, lattice, side-channel, and protocol-level cryptographic failures with bare-metal C++20/OpenMP and CUDA execution kernels, alongside verified mitigations and post-quantum (FIPS 203/204/205) reference checks.

---

## Scope & Research Principles

Crymeariver is designed around four core engineering principles:

1. **Reproducible Weaknesses, Not Hand-Waving:**  
   Every attack (`C1`–`C24`) is a self-contained, deterministic script with explicit success/failure counts and negative controls (e.g., `b=0` HNP control, RSA-OAEP against Hastad $e=3$, verify-before-release against Bellcore CRT faults, HMAC against SHA-256 length extension).
2. **Strict Target Boundaries:**  
   All targets are published historical factorizations (RSA-896, RSA-250) or locally generated seeded keys, oracles, and fault models. None of the demonstrations break properly generated, full-entropy RSA-3072 or P-384 keys.
3. **Bare-Metal & GPU Acceleration:**  
   Compute-intensive primitives—Montgomery CIOS modular exponentiation (`__uint128_t`), OpenMP + SIMD bucketed line-sieving, P-384 Jacobian arithmetic, and batched constant-time `pow_mod`—are implemented in standalone C++20 and CUDA (`sm_120`) with Python `ctypes` bindings.
4. **Defense-in-Depth & PQC Verification:**  
   Attack modules are paired with hardening reference implementations (RFC 6979 deterministic nonces, post-sign CRT verification, RSA-OAEP, low-$s$ canonicalization) and NIST ACVP vector length checks for ML-KEM (FIPS 203) and ML-DSA (FIPS 204) in `C13`.

---

## Workspace Layout

```text
crymeariver/
├── assets/                          # Project branding & visual assets
│   └── crymeariver_logo.jpg
├── challenges/                      # Proper challenges suite (C1–C24)
│   ├── run_all.py                   # Master runner regenerating RESULTS.md
│   └── c1_c2a_verify.py ... c24_lwe_bkz_ladder.py
├── pqc_and_formal/                  # Post-quantum & side-channel verification
│   ├── mlkem_keycheck.py
│   ├── slh_dsa_ref.py
│   └── test_sidechannels.py
├── crypto_kernels.cpp               # C++20 Montgomery CIOS, OpenMP/SIMD sieve, P-384 Jacobian
├── batch_modexp.cu                  # CUDA batched constant-time pow_mod (RTX 5060 Ti)
├── p384_hnp_challenge.py            # P-384 ECDSA Hidden Number Problem (Decimal-GSO LLL)
├── rsa896_3k3_challenges.py         # RSA-896 & RSA-3072 factoring / Wiener / shared-prime GCD
├── residual_attacks_and_solutions.py# Residual attack vectors & hardening controls
├── pca_analysis.py                  # Synthetic / simulated PCA side-channel demo
├── exponential_bypass_methods.py    # Shor QFT (N=15) & 35-bit smooth-relation sieve
├── RESULTS.md                       # Generated challenge suite output
├── CRYPTO_KERNELS.md                # C++20 & CUDA kernel architecture and benchmarks
└── README.md
```

---

## Setup & Build

### Python Environment
Requires **Python 3.10+**, `g++` (C++20 + OpenMP), and optionally CUDA `nvcc` and `sagemath`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Optional lattice extras (for C5, C24):
# pip install -r requirements-extras.txt
```

### C++20 & CUDA Kernels
```bash
# Build C++20 kernels & shared library (libcrypto_kernels.so)
make all && ./crypto_kernels

# Build CUDA batch ModExp (RTX 5060 Ti / sm_120)
/opt/cuda/bin/nvcc -O3 batch_modexp.cu -o batch_modexp && ./batch_modexp
```

### Run the Challenge Suite
Run all proper challenges (`C1`–`C13`) and regenerate [RESULTS.md](RESULTS.md):
```bash
python3 challenges/run_all.py
```

- **Challenges (`challenges/`):** `run_all.py` executes `C1`, `C2A`, `C2B`, `C4`, `C5`, `C6`, `C7` (if `sage` is installed), `C8`, `C9`, `C12`, and `C13` (if `a/` vectors are present). `C3`, `C10`, and `C11` are standalone scripts.
- **Standalone Demos:**
  - P-384 ECDSA HNP (Biased Nonce): `python3 p384_hnp_challenge.py` ([P384_HNP_WEAKNESS.md](P384_HNP_WEAKNESS.md))
  - RSA-896 & RSA-3072: `python3 rsa896_3k3_challenges.py` ([RSA_896_3K3_WEAKNESS.md](RSA_896_3K3_WEAKNESS.md))
  - Residual Attacks & Hardening: `python3 residual_attacks_and_solutions.py` ([RESIDUAL_ATTACKS_AND_SOLUTIONS.md](RESIDUAL_ATTACKS_AND_SOLUTIONS.md))
  - PCA Side-Channel Demo: `python3 pca_analysis.py`
  - Shor QFT (`N=15`) & 35-bit Sieve: `python3 exponential_bypass_methods.py` ([BYPASSING_EXPONENTIAL_SEARCH.md](BYPASSING_EXPONENTIAL_SEARCH.md))

---

## Observed Benchmarks (Ryzen 5 7600X + RTX 5060 Ti)

| Component | Workload | Measured Time |
| :--- | :--- | :--- |
| `crypto_kernels.cpp` | `bucketed_sieve_omp` (1M elements, 95 primes) | `2.49 ms` |
| `batch_modexp.cu` | `1,048,576 x 64-bit` CT `pow_mod` (RTX 5060 Ti) | `146.95 ms` |
| `nist_seed_bench.cu` | `4,294,967,296` ($2^{32}$) SHA-1 hashes (`sm_120`, `LOP3.B32`, RTX 5060 Ti) | `0.342 s` (`12.55 GH/s`) |
| `nist_seed_bench.cpp` | `20,000,000` SHA-1 hashes (Ryzen 5 7600X OpenMP) | `0.916 s` (`21.84 MH/s`) |
| `p384_hnp_challenge.py` | 22x22 Decimal-GSO LLL (32-bit MSB bias) | `~80–95 s per recovery` |
| `rsa896_3k3_challenges.py` | RSA-3072 keygen / shared-prime `gcd` / Wiener | `5–110+ s (random)` / `0.0145 ms` / `0.12 ms` |
| `exponential_bypass_methods.py` | Shor QFT (`N=15`) / Smooth-Relation Sieve (35-bit) | `3.27 ms` / `49.68 ms` |

---

## Claims vs. Evidence

| Item | Claim | Evidence / Scope |
| :--- | :--- | :--- |
| `C1` (RSA-896), `C2A` (RSA-250) | Published factor verification | Checks `p*q == N` + 40-round Miller-Rabin (not a factoring run) |
| `C2B`, `C3`, `C4`, `C5`, `C6`, `C7`, `C8`, `C9`, `C10`, `C12` | Seeded local challenges | Reproducible local keys/faults/oracles; see [RESULTS.md](RESULTS.md) |
| `C13` (ML-KEM / ML-DSA) | ACVP vector length check | Checks `ek/dk/pk/sk` byte lengths & `tcId` against `a/` |
| `C11` (ASCAD) | Real-trace CPA & PCA-Template | On `data/ASCAD.h5` (50x2,000 subsets): 1st-order CPA (`97/256`) and class-mean PCA-Template (`186.0/256` median) both stay near random on masked traces |

---

## Challenge Index (`C1`–`C24`)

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
| `C11` | `c11_ascad_pca.py` | Real `ASCAD.h5` 1st-order CPA + 50-subset PCA-Template + shuffled control |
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
| `C25` | `c25_sha1_space_probes.py` | Differential, $\mathbb{F}_2$ ANF degree, and Grover ($N=1024$) space probes |
| `C26` | `c26_boneh_durfee.sage` | Boneh-Durfee small-$d$ ($d < N^{0.292}$) via Herrmann-May LLL + resultant ($\delta=0.27$, SageMath) |
| `C27` | `c27_kocher_timing.py` | Kocher differential timing attack on variable-time modexp + constant-time `libcrypto_kernels.so` control |
| `C28` | `c28_ecdsa_lcg_nonces.py` | ECDSA P-256 key recovery from 3 LCG-linked nonces via `fpylll` LLL + CSPRNG negative control |

---

## Documentation & Metadata
- [CRYPTO_KERNELS.md](CRYPTO_KERNELS.md) — C++20 & CUDA kernel architecture and benchmarks
- [PCA_REPORT.md](PCA_REPORT.md) — Synthetic PCA & real `ASCAD.h5` side-channel evaluation report
- [CHALLENGE_WEAKNESSES.md](CHALLENGE_WEAKNESSES.md) — Weaknesses & remediations for `C14`–`C24` and NIST curve seeds
- [RESULTS.md](RESULTS.md) — Generated challenge suite results
