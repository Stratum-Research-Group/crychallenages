# Principal Component Analysis (PCA) & Side-Channel Report

## 1. Synthetic PCA Side-Channel Demo (`pca_analysis.py`)
- **Method:** Pure-Python mean-centering, covariance matrix, and Jacobi eigenvalue decomposition (zero external dependencies).
- **Workload:** `60` simulated 8-sample traces (`seed=42`) with correlated bit-1 leakage.
- **Observed Result:** `PC1` explained variance ratio `0.6124` (`PC2`: `0.0868`), cleanly separating `bit=0` (`mean = -1.1958`) from `bit=1` (`mean = +1.1958`).

---

## 2. Real `ASCAD.h5` Evaluation (`challenges/c11_ascad_pca.py`)
- **Dataset:** `data/ASCAD.h5` (`10,000` `Profiling_traces` + `10,000` `Attack_traces`, `700` samples/trace, target AES S-box byte `2`).
- **1st-Order CPA (`2,000` traces):** `key_rank = 97/256` (near random, as expected for first-order masked ATmega8515 traces).
- **10-Component PCA Class-Mean Template (`50` seeded `2,000`-trace subsets):**
  - Fit `mean` and `SVD` on all `10,000` `Profiling_traces`; scored disjoint `Attack_traces` subsets using pooled-variance distance.
  - **Real labels (`50 x 2,000` subsets):** `median_rank = 186.0/256`
  - **Shuffled-label negative control (`50 x 2,000` subsets):** `shuffled_ctrl = 144.5/256`
  - **Key Takeaway:** Both real and shuffled-label class-mean templates stay near random rank on first-order masked `ASCAD.h5` traces; any single-digit rank on a single 2,000-trace prefix is a ~1.5% chance draw rather than exploitable 1st-order leakage.

---

## 3. Defensive Takeaways
1. **First-order masking** cancels both 1st-order CPA and unmasked class-mean PCA templates.
2. **Multi-subset evaluation + shuffled-label controls** are mandatory in side-channel benchmarking to avoid mistaking lucky single-prefix draws for leakage.
