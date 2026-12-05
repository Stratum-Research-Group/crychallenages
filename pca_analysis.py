#!/usr/bin/env python3
"""
Principal Component Analysis (PCA) for Cryptographic Side-Channel Leakage.

Pure-Python (zero external dependencies) PCA via covariance matrix + Jacobi
eigenvalue decomposition, applied to simulated power/timing traces to
separate secret-bit=0 vs secret-bit=1 populations.
Requires Python 3.10+.
"""

import math
import random


def mean_center(X: list[list[float]]) -> tuple[list[list[float]], list[float]]:
    n = len(X)
    d = len(X[0])
    means = [sum(X[i][j] for i in range(n)) / n for j in range(d)]
    centered = [[X[i][j] - means[j] for j in range(d)] for i in range(n)]
    return centered, means


def covariance_matrix(Xc: list[list[float]]) -> list[list[float]]:
    n = len(Xc)
    d = len(Xc[0])
    cov = [[0.0] * d for _ in range(d)]
    for i in range(d):
        for j in range(i, d):
            val = sum(Xc[k][i] * Xc[k][j] for k in range(n)) / (n - 1)
            cov[i][j] = val
            cov[j][i] = val
    return cov


def jacobi_eigen(A: list[list[float]], max_iter: int = 100) -> tuple[list[float], list[list[float]]]:
    """Symmetric matrix eigenvalues and eigenvectors via Jacobi rotations."""
    d = len(A)
    M = [list(row) for row in A]
    V = [[1.0 if i == j else 0.0 for j in range(d)] for i in range(d)]

    for _ in range(max_iter * d * d):
        # Find largest off-diagonal element
        p, q, max_val = 0, 1, 0.0
        for i in range(d):
            for j in range(i + 1, d):
                if abs(M[i][j]) > max_val:
                    max_val = abs(M[i][j])
                    p, q = i, j
        if max_val < 1e-12:
            break

        if abs(M[p][p] - M[q][q]) < 1e-15:
            theta = math.pi / 4.0
        else:
            theta = 0.5 * math.atan2(2.0 * M[p][q], M[p][p] - M[q][q])
        c, s = math.cos(theta), math.sin(theta)

        for i in range(d):
            if i != p and i != q:
                mip, miq = M[i][p], M[i][q]
                M[i][p] = M[p][i] = c * mip + s * miq
                M[i][q] = M[q][i] = -s * mip + c * miq

        mpp, mqq, mpq = M[p][p], M[q][q], M[p][q]
        M[p][p] = c * c * mpp + 2.0 * s * c * mpq + s * s * mqq
        M[q][q] = s * s * mpp - 2.0 * s * c * mpq + c * c * mqq
        M[p][q] = M[q][p] = 0.0

        for i in range(d):
            vip, viq = V[i][p], V[i][q]
            V[i][p] = c * vip + s * viq
            V[i][q] = -s * vip + c * viq

    eigenvalues = [M[i][i] for i in range(d)]
    # Columns of V are eigenvectors; transpose to list of eigenvectors
    eigenvectors = [[V[row][col] for row in range(d)] for col in range(d)]
    paired = sorted(zip(eigenvalues, eigenvectors), key=lambda x: x[0], reverse=True)
    return [p[0] for p in paired], [p[1] for p in paired]


def pca_fit_transform(X: list[list[float]], n_components: int = 2) -> tuple[list[list[float]], list[float]]:
    Xc, _ = mean_center(X)
    cov = covariance_matrix(Xc)
    eigvals, eigvecs = jacobi_eigen(cov)
    total_var = sum(max(v, 0.0) for v in eigvals)
    explained = [max(v, 0.0) / total_var for v in eigvals[:n_components]]
    comps = eigvecs[:n_components]
    projected = [[sum(row[k] * comp[k] for k in range(len(row))) for comp in comps] for row in Xc]
    return projected, explained


def main():
    rng = random.Random(42)
    n_traces = 60
    n_features = 8
    X, labels = [], []

    # Simulate 8-sample power traces where bit=1 adds a correlated leakage signature
    leak_dir = [0.5, 1.2, -0.8, 1.5, 0.3, -1.1, 0.9, 0.4]
    for i in range(n_traces):
        bit = i % 2
        base = [rng.gauss(0.0, 0.4) for _ in range(n_features)]
        if bit == 1:
            base = [base[j] + leak_dir[j] for j in range(n_features)]
        X.append(base)
        labels.append(bit)

    proj, explained = pca_fit_transform(X, n_components=2)
    pc1_bit0 = [proj[i][0] for i in range(n_traces) if labels[i] == 0]
    pc1_bit1 = [proj[i][0] for i in range(n_traces) if labels[i] == 1]
    mean0 = sum(pc1_bit0) / len(pc1_bit0)
    mean1 = sum(pc1_bit1) / len(pc1_bit1)

    print("=== PCA Side-Channel Trace Analysis (60 traces x 8 features) ===")
    print(f"Explained variance ratio (PC1, PC2): {explained[0]:.4f}, {explained[1]:.4f}")
    print(f"PC1 mean (bit=0): {mean0:+.4f} | PC1 mean (bit=1): {mean1:+.4f}")
    assert abs(mean1 - mean0) > 1.5
    print("SUCCESS: PC1 cleanly separates secret-bit=0 and secret-bit=1 traces.")


if __name__ == "__main__":
    main()
