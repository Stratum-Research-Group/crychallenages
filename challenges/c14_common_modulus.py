#!/usr/bin/env python3
"""
C14: RSA Common Modulus Attack (2048-bit, 200 seeded trials).
If the same message m is encrypted under (N, e1) and (N, e2) with gcd(e1, e2) == 1,
m is recovered without factoring N via Extended GCD: a*e1 + b*e2 = 1.
"""

import math
import random
import time
from cryptography.hazmat.primitives.asymmetric import rsa


def egcd(a: int, b: int) -> tuple[int, int, int]:
    if a == 0:
        return b, 0, 1
    g, y, x = egcd(b % a, a)
    return g, x - (b // a) * y, y


def main():
    t0 = time.perf_counter()
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    n = key.public_key().public_numbers().n
    e1, e2 = 65537, 17
    g, a, b = egcd(e1, e2)
    assert g == 1

    rng = random.Random(2026)
    trials = 200
    ok = 0
    for _ in range(trials):
        m = rng.randrange(2, n - 1)
        c1 = pow(m, e1, n)
        c2 = pow(m, e2, n)
        p1 = pow(c1, a, n) if a >= 0 else pow(pow(c1, -1, n), -a, n)
        p2 = pow(c2, b, n) if b >= 0 else pow(pow(c2, -1, n), -b, n)
        if (p1 * p2) % n == m:
            ok += 1

    ms = (time.perf_counter() - t0) * 1000
    assert ok == trials
    # Negative control: different moduli (n1 != n2) with coprime e1, e2; egcd attack runs but fails
    key2 = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    n2 = key2.public_key().public_numbers().n
    ctrl_ok = 0
    for _ in range(trials):
        m = rng.randrange(2, min(n, n2) - 1)
        c1 = pow(m, e1, n)
        c2 = pow(m, e2, n2)
        p1 = pow(c1, a, n) if a >= 0 else pow(pow(c1, -1, n), -a, n)
        p2 = pow(c2, b, n) if b >= 0 else pow(pow(c2, -1, n), -b, n)
        if (p1 * p2) % n == m:
            ctrl_ok += 1
    assert ctrl_ok == 0
    print(f"C14 RSA Common Modulus (2048-bit, e1={e1}, e2={e2}): {ok}/{trials} recovered, diffmod_ctrl={ctrl_ok}/{trials} ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
