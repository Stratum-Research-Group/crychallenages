#!/usr/bin/env python3
"""
C2B: Scaled RSA Factoring Ladder (Pollard's rho + Brent) across 35-bit, 48-bit, and 60-bit semiprimes.
Records bit length, decimal digits, and wall time.
"""

import math
import random
import time


def pollard_rho_brent(n: int, seed: int = 1) -> int:
    if n % 2 == 0:
        return 2
    rng = random.Random(seed)
    while True:
        y = rng.randrange(1, n)
        c = rng.randrange(1, n)
        m = 128
        g, r, q = 1, 1, 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = (q * abs(x - y)) % n
                g = math.gcd(q, n)
                k += m
            r *= 2
        if g == n:
            while True:
                ys = (ys * ys + c) % n
                g = math.gcd(abs(x - ys), n)
                if g > 1:
                    break
        if 1 < g < n:
            return g


def main():
    cases = [
        ("35-bit", 131071, 131101),
        ("48-bit", 16777213, 16777259),
        ("60-bit", 1073741789, 1073741827),
    ]
    for label, p_true, q_true in cases:
        N = p_true * q_true
        t0 = time.perf_counter()
        f = pollard_rho_brent(N, seed=42)
        ms = (time.perf_counter() - t0) * 1000
        assert N % f == 0 and 1 < f < N
        print(f"C2B {label} ({len(str(N))} digits): {N} -> {f} x {N // f} ({ms:.2f} ms)")


if __name__ == "__main__":
    main()
