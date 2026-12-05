# Cryptographic Challenges & Hardening Demos

Requires **Python 3.10+**.

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Scripts
- **P-384 ECDSA HNP (Biased Nonce) Demo:** `python3 p384_hnp_challenge.py` — see [P384_HNP_WEAKNESS.md](P384_HNP_WEAKNESS.md)
- **RSA-896 & RSA-3072 Demos:** `python3 rsa896_3k3_challenges.py` — see [RSA_896_3K3_WEAKNESS.md](RSA_896_3K3_WEAKNESS.md)
- **Residual Attacks & Hardening:** `python3 residual_attacks_and_solutions.py` — see [RESIDUAL_ATTACKS_AND_SOLUTIONS.md](RESIDUAL_ATTACKS_AND_SOLUTIONS.md)
- **Principal Component Analysis (PCA) Side-Channel Demo:** `python3 pca_analysis.py`
- **Exponential-Bypass Methods (Shor QFT & Smooth-Relation Sieve):** `python3 exponential_bypass_methods.py` — see [BYPASSING_EXPONENTIAL_SEARCH.md](BYPASSING_EXPONENTIAL_SEARCH.md)
- **C++20 ModExp, Line-Sieve & RSA Decrypt Kernels:** `g++ -O3 -march=native -std=c++20 crypto_kernels.cpp -o crypto_kernels && ./crypto_kernels` — see [CRYPTO_KERNELS.md](CRYPTO_KERNELS.md)
