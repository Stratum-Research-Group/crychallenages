#!/usr/bin/env python3
"""
C20: Franklin-Reiter Related-Message RSA Attack (e=3, 2048-bit, 50 seeded trials).
Recovers m from c1 = m^3 mod N and c2 = (m + delta)^3 mod N via polynomial GCD.
"""

import random
import time
from cryptography.hazmat.primitives.asymmetric import rsa


def poly_gcd(a: list[int], b: list[int], n: int) -> list[int]:
    while b and any(b):
        # polynomial remainder a mod b over Z/nZ
        a = list(a)
        while len(a) >= len(b) and any(a):
            if a[-1] == 0:
                a.pop()
                continue
            coef = (a[-1] * pow(b[-1], -1, n)) % n
            shift = len(a) - len(b)
            for i in range(len(b)):
                a[i + shift] = (a[i + shift] - coef * b[i]) % n
            while a and a[-1] == 0:
                a.pop()
        a, b = b, a
    return a


def main():
    key = rsa.generate_private_key(public_exponent=3, key_size=2048)
    n = key.public_key().public_numbers().n
    rng = random.Random(2026)
    trials = 50
    ok = 0
    t0 = time.perf_counter()
    for _ in range(trials):
        m = rng.randrange(2, n - 1)
        delta = rng.randrange(1, 1 << 64)
        c1 = pow(m, 3, n)
        c2 = pow(m + delta, 3, n)
        # f1(x) = x^3 - c1, f2(x) = (x + delta)^3 - c2
        f1 = [(-c1) % n, 0, 0, 1]
        f2 = [(pow(delta, 3, n) - c2) % n, (3 * delta * delta) % n, (3 * delta) % n, 1]
        g = poly_gcd(f1, f2, n)
        if len(g) == 2:
            m_rec = (-g[0] * pow(g[1], -1, n)) % n
            if m_rec == m:
                ok += 1
    ms = (time.perf_counter() - t0) * 1000
    assert ok == trials
    # Negative control: unrelated random messages have gcd degree 0 (0/50 recovered)
    ctrl_ok = 0
    for _ in range(trials):
        m1, m2 = rng.randrange(2, n - 1), rng.randrange(2, n - 1)
        f1 = [(-pow(m1, 3, n)) % n, 0, 0, 1]
        f2 = [(-pow(m2, 3, n)) % n, 0, 0, 1]
        if len(poly_gcd(f1, f2, n)) == 2:
            ctrl_ok += 1
    assert ctrl_ok == 0
    print(f"C20 Franklin-Reiter (2048-bit, e=3): {ok}/{trials} recovered, unrelated_ctrl={ctrl_ok}/{trials} ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
