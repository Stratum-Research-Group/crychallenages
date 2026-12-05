# Changelog

## `crymeariver` Milestones
- **Initial Suite:** Added P-384 ECDSA HNP LLL solver (`p384_hnp_challenge.py`), RSA-896 / RSA-3072 demos (`rsa896_3k3_challenges.py`), residual hardening (`residual_attacks_and_solutions.py`), and write-ups.
- **Review & PCA:** Addressed review feedback (relative links, 3-trial HNP, Python 3.10+ notes, `README.md`, `requirements.txt`) and added pure-Python PCA side-channel analysis (`pca_analysis.py`).
- **Proper Challenges & Hardening:** Added `C1`–`C24` (`challenges/`), `fpylll` BKZ-20 (`P-384 b=8`, `LWE n=20..40`), SageMath Coppersmith (`C7`, `beta=0.5`), ASCAD 1st/2nd-order CPA & PCA-Template (`C11`), `mlkem_keycheck` (`C13`), `RESULTS.md`, `pqc_and_formal/`, and renamed repo to `crymeariver`.
