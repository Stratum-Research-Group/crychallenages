# Changelog

## `crychallenages` Milestones
- **Initial Suite:** Added P-384 ECDSA HNP LLL solver (`p384_hnp_challenge.py`), RSA-896 / RSA-3072 demos (`rsa896_3k3_challenges.py`), residual hardening (`residual_attacks_and_solutions.py`), and write-ups.
- **Review & PCA:** Addressed review feedback (relative links, 3-trial HNP, Python 3.10+ notes, `README.md`, `requirements.txt`) and added pure-Python PCA side-channel analysis (`pca_analysis.py`).
- **Exponential-Bypass & Kernels:** Added Shor QFT & smooth-relation sieve (`exponential_bypass_methods.py`), C++20 kernels (`crypto_kernels.cpp`), CUDA batch ModExp (`batch_modexp.cu`), Python `ctypes` bindings (`kernels_ctypes.py`), `pytest` suite (`tests/test_all.py`), GitHub Actions CI, and Apache-2.0 `LICENSE`.
