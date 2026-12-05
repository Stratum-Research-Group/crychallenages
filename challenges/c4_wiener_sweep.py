#!/usr/bin/env python3
"""
C4: Wiener Small-d Attack Sweep across delta in {0.20, 0.25, 0.28, 0.30, 0.33, 0.40}.
Uses 1024-bit moduli (20 seeded keys per delta) to measure the 0.25 threshold.
"""

import math
import random
import time
from cryptography.hazmat.primitives.asymmetric import rsa


def wiener_attack(e: int, n: int) -> int | None:
    num, den = e, n
    n0, n1, d0, d1 = 0, 1, 1, 0
    while den:
        q = num // den
        num, den = den, num - q * den
        k, d = q * n1 + n0, q * d1 + d0
        n0, n1, d0, d1 = n1, k, d1, d
        if k == 0 or (e * d - 1) % k != 0:
            continue
        phi = (e * d - 1) // k
        b = n - phi + 1
        disc = b * b - 4 * n
        if disc >= 0:
            r = math.isqrt(disc)
            if r * r == disc and (b + r) % 2 == 0:
                return d
    return None


def main():
    key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    priv = key.private_numbers()
    n = key.public_key().public_numbers().n
    phi = (priv.p - 1) * (priv.q - 1)
    rng = random.Random(2026)

    for delta in (0.20, 0.25, 0.28, 0.30, 0.33, 0.40):
        bits = int(n.bit_length() * delta)
        ok = 0
        trials = 20
        t0 = time.perf_counter()
        for _ in range(trials):
            while True:
                d = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
                if math.gcd(d, phi) == 1:
                    break
            e = pow(d, -1, phi)
            if wiener_attack(e, n) == d:
                ok += 1
        ms = (time.perf_counter() - t0) * 1000
        print(f"C4 Wiener (1024-bit, delta={delta:.2f}): {ok}/{trials} recovered ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
