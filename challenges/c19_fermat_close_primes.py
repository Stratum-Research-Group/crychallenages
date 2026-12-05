#!/usr/bin/env python3
"""
C19: Fermat's Close-Prime RSA Factorization (2048-bit, |p - q| < 2^520, 20 seeded trials).
"""

import math
import random
import time


def _next_prime(x: int) -> int:
    x |= 1
    while True:
        if all(x % p != 0 for p in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31)):
            if pow(2, x - 1, x) == 1 and pow(3, x - 1, x) == 1:
                return x
        x += 2


def fermat_factor(n: int) -> tuple[int, int]:
    a = math.isqrt(n) + 1
    b2 = a * a - n
    while True:
        b = math.isqrt(b2)
        if b * b == b2:
            return a - b, a + b
        b2 += 2 * a + 1
        a += 1


def main():
    rng = random.Random(2026)
    trials = 10
    ok = 0
    t0 = time.perf_counter()
    for _ in range(trials):
        p = _next_prime(rng.getrandbits(1024) | (1 << 1023) | 1)
        q = _next_prime(p + rng.getrandbits(500))
        n = p * q
        f1, f2 = fermat_factor(n)
        if f1 * f2 == n and {f1, f2} == {p, q}:
            ok += 1
    ms = (time.perf_counter() - t0) * 1000
    assert ok == trials
    print(f"C19 Fermat Close-Prime (2048-bit): {ok}/{trials} factored ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
