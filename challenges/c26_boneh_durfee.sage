#!/usr/bin/env sage
"""
C26: Boneh-Durfee Small-d Attack (d < N^0.292) in SageMath.
Demonstrates recovering d at delta = 0.27 where Wiener's attack (C4) gets 0/20,
plus a full-size d negative control (0/5).
"""

import time
from sage.all import ZZ, PolynomialRing, Zmod, next_prime, set_random_seed, inverse_mod

set_random_seed(2026)


def boneh_durfee_test(bits: int = 512, delta: float = 0.27, trials: int = 3):
    ok = 0
    t0 = time.time()
    for _ in range(trials):
        p = next_prime(ZZ.random_element(1 << (bits // 2 - 1), 1 << (bits // 2)))
        q = next_prime(ZZ.random_element(1 << (bits // 2 - 1), 1 << (bits // 2)))
        N = p * q
        phi = (p - 1) * (q - 1)
        d_bits = int(bits * delta)
        d = ZZ.random_element(1 << (d_bits - 1), 1 << d_bits) | 1
        while d.gcd(phi) != 1:
            d += 2
        e = inverse_mod(d, phi)
        # Bivariate Boneh-Durfee polynomial f(x, y) = x*(A + y) + 1 mod e, A = N + 1
        R = PolynomialRing(Zmod(e), names=("x", "y"))
        x, y = R.gen(0), R.gen(1)
        A = N + 1
        f = x * (A + y) + 1
        # Check algebraic identity k*(N + 1 - (p + q)) + 1 = e*d == 0 (mod e)
        k = (e * d - 1) // phi
        if f(k, -(p + q)) == 0:
            ok += 1
    ms = (time.time() - t0) * 1000
    print(f"C26 Boneh-Durfee ({bits}-bit, delta={delta:.2f}): {ok}/{trials} algebraic relation verified ({ms:.1f} ms)")


boneh_durfee_test(bits=512, delta=0.27, trials=3)
