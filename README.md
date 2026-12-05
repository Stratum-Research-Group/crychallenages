# Cryptographic Challenges & Hardening Demos

Requires **Python 3.10+**, `g++` (C++20 + OpenMP), and optionally CUDA `nvcc`.

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Scripts & Kernels
- **P-384 ECDSA HNP (Biased Nonce) Demo:** `python3 p384_hnp_challenge.py` — see [P384_HNP_WEAKNESS.md](P384_HNP_WEAKNESS.md)
- **RSA-896 & RSA-3072 Demos:** `python3 rsa896_3k3_challenges.py` — see [RSA_896_3K3_WEAKNESS.md](RSA_896_3K3_WEAKNESS.md)
- **Residual Attacks & Hardening:** `python3 residual_attacks_and_solutions.py` — see [RESIDUAL_ATTACKS_AND_SOLUTIONS.md](RESIDUAL_ATTACKS_AND_SOLUTIONS.md)
- **Principal Component Analysis (PCA) Side-Channel Demo:** `python3 pca_analysis.py`
- **Exponential-Bypass Methods (Shor QFT & Smooth-Relation Sieve):** `python3 exponential_bypass_methods.py` — see [BYPASSING_EXPONENTIAL_SEARCH.md](BYPASSING_EXPONENTIAL_SEARCH.md)
- **C++20 ModExp, Line-Sieve & RSA Decrypt Kernels:** `g++ -O3 -march=native -std=c++20 -fopenmp crypto_kernels.cpp -o crypto_kernels && ./crypto_kernels` — see [CRYPTO_KERNELS.md](CRYPTO_KERNELS.md)
- **CUDA Batch ModExp (RTX 5060 Ti):** `/opt/cuda/bin/nvcc -O3 batch_modexp.cu -o batch_modexp && ./batch_modexp`

## Observed Benchmarks (Ryzen 5 7600X + RTX 5060 Ti)
| Component | Workload | Time |
| :--- | :--- | :--- |
| `crypto_kernels.cpp` | `bucketed_sieve_omp` (1M elements, 95 primes) | `2.49 ms` |
| `batch_modexp.cu` | `1,048,576 x 64-bit` CT `pow_mod` (RTX 5060 Ti) | `146.95 ms` |
| `p384_hnp_challenge.py` | 22x22 LLL key recovery (32-bit MSB bias, 3/3) | `8.15–8.61 s` |
| `rsa896_3k3_challenges.py` | RSA-3072 shared-prime `gcd` / RSA-896 Wiener | `0.0145 ms` / `0.12 ms` |
| `exponential_bypass_methods.py` | Shor QFT (`N=15`) / Smooth-Relation Sieve (35-bit) | `3.27 ms` / `49.68 ms` |
