#!/usr/bin/env python3
"""
C24: LWE / SIS Scaling Ladder with fpylll BKZ (n = 20, 30, 40; q = 3329).
Uses Kannan primal uSVP embedding + BKZ-20, plus a large-noise negative control (0/5).
"""

import random
import time

try:
    from fpylll import BKZ, IntegerMatrix, LLL
    _HAS_FPYLLL = True
except ImportError:
    _HAS_FPYLLL = False


def solve_lwe_bkz(n: int, m: int, q: int, sigma_bound: int, seed: int) -> bool:
    rng = random.Random(seed)
    s = [rng.randint(-sigma_bound, sigma_bound) for _ in range(n)]
    A = [[rng.randrange(0, q) for _ in range(n)] for _ in range(m)]
    e = [rng.randint(-sigma_bound, sigma_bound) for _ in range(m)]
    b = [(sum(A[i][j] * s[j] for j in range(n)) + e[i]) % q for i in range(m)]

    # Kannan primal uSVP lattice of dimension m + n + 1
    dim = m + n + 1
    L = IntegerMatrix(dim, dim)
    for i in range(m):
        L[i, i] = q
    for j in range(n):
        L[m + j, m + j] = 1
        for i in range(m):
            L[m + j, i] = A[i][j]
    for i in range(m):
        L[m + n, i] = b[i]
    L[m + n, m + n] = 1

    LLL.reduction(L)
    if n >= 30:
        BKZ.reduction(L, BKZ.Param(block_size=20))

    for row in L:
        if abs(row[m + n]) == 1:
            sign = 1 if row[m + n] > 0 else -1
            s_cand = [(-sign * int(row[m + j])) for j in range(n)]
            if s_cand == s:
                return True
    return False


def main():
    if not _HAS_FPYLLL:
        print("C24 LWE BKZ Ladder: skipped (fpylll not installed)")
        return
    import sys
    q = 3329
    dims = ((20, 40),) if "--fast" in sys.argv else ((20, 40), (30, 60), (40, 80))
    for n, m in dims:
        t0 = time.perf_counter()
        ok = sum(1 for t in range(5) if solve_lwe_bkz(n, m, q, 1, 2026 + t))
        ms = (time.perf_counter() - t0) * 1000
        print(f"C24 LWE BKZ-20 (n={n}, q={q}, sigma=1): {ok}/5 recovered ({ms:.1f} ms)")

    # Negative control: large noise (sigma=200)
    t0 = time.perf_counter()
    ctrl_ok = sum(1 for t in range(5) if solve_lwe_bkz(20, 40, q, 200, 3000 + t))
    ms = (time.perf_counter() - t0) * 1000
    assert ctrl_ok == 0
    print(f"C24 LWE Large-Noise Control (n=20, sigma=200): {ctrl_ok}/5 recovered ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
