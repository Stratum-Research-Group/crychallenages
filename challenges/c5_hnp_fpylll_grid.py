#!/usr/bin/env python3
"""
C5: ECDSA Biased-Nonce HNP Grid (P-256 & P-384) using fpylll LLL.
Tests b in {32, 24, 16, 12, 8} and b=0 negative control (uniform nonces).
"""

import hashlib
import random
import time
from cryptography.hazmat.primitives.asymmetric import ec
try:
    from fpylll import BKZ, IntegerMatrix, LLL
    _HAS_FPYLLL = True
except ImportError:
    _HAS_FPYLLL = False

CURVES = {
    "P-256": (ec.SECP256R1(), 256, 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551),
    "P-384": (ec.SECP384R1(), 384, 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFC7634D81F4372DDF581A0DB248B0A77AECEC196ACCC52973),
}


def solve_hnp_fpylll(sigs: list[tuple[int, int, int]], bits: int, n: int, bias_bits: int) -> int | None:
    m = len(sigs)
    dim = m + 2
    L = IntegerMatrix(dim, dim)
    scale = 1 << bias_bits
    for i, (r, s, h) in enumerate(sigs):
        s_inv = pow(s, -1, n)
        L[i, i] = n * scale
        L[m, i] = ((s_inv * r) % n) * scale
        L[m + 1, i] = ((s_inv * h) % n) * scale
    L[m, m] = 1
    L[m + 1, m + 1] = 1 << bits
    LLL.reduction(L)
    if bits == 384 and 0 < bias_bits <= 8:
        BKZ.reduction(L, BKZ.Param(block_size=20))
    target = 1 << bits
    for row in L:
        if abs(row[m + 1]) == target:
            sign = 1 if row[m + 1] > 0 else -1
            d_cand = (sign * int(row[m])) % n
            if d_cand != 0:
                return d_cand
    return None


def run_cell(name: str, curve, bits: int, n: int, b: int, m: int, trials: int = 10):
    rng = random.Random(1000 * b + m)
    ok = 0
    t0 = time.perf_counter()
    k_bound = (1 << (bits - b)) if b > 0 else n
    for _ in range(trials):
        d = rng.randrange(1, n)
        pub = ec.derive_private_key(d, curve).public_key().public_numbers()
        sigs = []
        for i in range(m):
            k = rng.randrange(1, k_bound)
            r = ec.derive_private_key(k, curve).public_key().public_numbers().x % n
            h = int.from_bytes(hashlib.sha256(f"{i}".encode()).digest(), "big") % n
            s = (pow(k, -1, n) * (h + r * d)) % n
            sigs.append((r, s, h))
        d_rec = solve_hnp_fpylll(sigs, bits, n, b)
        if d_rec is not None and ec.derive_private_key(d_rec, curve).public_key().public_numbers() == pub:
            ok += 1
    ms = (time.perf_counter() - t0) * 1000
    print(f"C5 {name} (b={b:2d}, m={m:3d}): {ok}/{trials} recovered ({ms:.1f} ms)")


def main():
    if not _HAS_FPYLLL:
        print("C5 HNP Grid: skipped (fpylll not installed)")
        return
    for name, (curve, bits, n) in CURVES.items():
        for b, m in [(32, 14), (24, 20), (16, 30), (12, 40), (8, 60), (0, 50)]:
            run_cell(name, curve, bits, n, b, m, trials=10)


if __name__ == "__main__":
    main()
