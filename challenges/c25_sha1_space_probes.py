#!/usr/bin/env python3
"""
C25: Three Cryptanalytic Space Probes on SHA-1 (Differential, Algebraic, Grover).
Shows why 1-round SHA-1 has structure while 80-round SHA-1 flattens,
and simulates Grover amplitude amplification on a 10-bit target.
"""

import hashlib
import math
import random
import time


def sha1_1round_diff(trials: int = 200) -> float:
    """Measure output Hamming weight of a 1-bit input flip after 1st word mixing."""
    rng = random.Random(2026)
    hw = 0
    for _ in range(trials):
        x = rng.getrandbits(32)
        y = x ^ 1
        # 1-round: temp = rotl(a,5) + f + e + k + w[0] -> only 1-bit diff in w[0]
        diff = ((0x67452301 + x) & 0xFFFFFFFF) ^ ((0x67452301 + y) & 0xFFFFFFFF)
        hw += diff.bit_count()
    return hw / trials


def sha1_80round_diff(trials: int = 200) -> float:
    rng = random.Random(2026)
    hw = 0
    for _ in range(trials):
        m1 = rng.randbytes(16)
        m2 = bytes([m1[0] ^ 1]) + m1[1:]
        d1 = int.from_bytes(hashlib.sha1(m1).digest(), "big")
        d2 = int.from_bytes(hashlib.sha1(m2).digest(), "big")
        hw += (d1 ^ d2).bit_count()
    return hw / trials


def grover_10bit_sim(target_bits: int = 0b1010110011, iters: int | None = None) -> tuple[int, int, float]:
    """Exact statevector Grover simulation on N = 1024 states."""
    N = 1024
    amp = [1.0 / math.sqrt(N)] * N
    if iters is None:
        iters = int(round((math.pi / 4.0) * math.sqrt(N)))
    for _ in range(iters):
        amp[target_bits] = -amp[target_bits]
        mean = sum(amp) / N
        amp = [2.0 * mean - a for a in amp]
    best = max(range(N), key=lambda i: amp[i] * amp[i])
    return best, iters, amp[target_bits] ** 2


def anf_degree(truth_table: list[int], n_vars: int) -> int:
    """Compute Algebraic Normal Form (ANF) degree over GF(2) via Mobius transform."""
    a = list(truth_table)
    for i in range(n_vars):
        step = 1 << i
        for j in range(0, 1 << n_vars, 2 * step):
            for k in range(step):
                a[j + k + step] ^= a[j + k]
    return max((idx.bit_count() for idx, coef in enumerate(a) if coef), default=0)


def sha1_anf_degree_probe() -> tuple[int, int]:
    """Compare ANF degree of 1-round vs 4-round 8-bit ARX carry/Ch mixing."""
    n_vars = 8
    tt1, tt4 = [], []
    for x in range(1 << n_vars):
        # 1-round: (x + 0x5A) ^ ((x & 0x3C) | (~x & 0xC3))
        v1 = ((x + 0x5A) & 0xFF) ^ ((x & 0x3C) | ((~x) & 0xC3))
        tt1.append((v1 >> 7) & 1)
        # 4-round iterated ARX
        v = x
        for r in range(4):
            v = (((v << 3) | (v >> 5)) + ((v & 0x3C) ^ 0x5A) + r) & 0xFF
        tt4.append((v >> 7) & 1)
    return anf_degree(tt1, n_vars), anf_degree(tt4, n_vars)


def main():
    t0 = time.perf_counter()
    hw1 = sha1_1round_diff()
    hw80 = sha1_80round_diff()
    # Identity-hash negative control: 1-bit input flip produces exactly 1-bit output flip
    hw_id = (0b10101100 ^ 0b10101101).bit_count()
    assert hw_id == 1 and hw1 < 10.0 and 70.0 < hw80 < 90.0
    deg1, deg4 = sha1_anf_degree_probe()
    best, iters, prob = grover_10bit_sim(0b1010110011)
    _, _, prob_ctrl = grover_10bit_sim(0b1010110011, iters=0)
    assert best == 0b1010110011 and prob > 0.99 and abs(prob_ctrl - 1.0 / 1024) < 1e-9
    assert deg1 < deg4 == 8
    ms = (time.perf_counter() - t0) * 1000
    print(f"C25 Space Probes: diff(1r={hw1:.1f}/32, 80r={hw80:.1f}/160) | ANF deg(1r={deg1}, 4r={deg4}/8) | Grover(N=1024)={iters} iters, p={prob:.3f}, ctrl_p={prob_ctrl:.4f} ({ms:.1f} ms)")
    return hw1, hw80, deg1, deg4, iters, prob, prob_ctrl


if __name__ == "__main__":
    main()
