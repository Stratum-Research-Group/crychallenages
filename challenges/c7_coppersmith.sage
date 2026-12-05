#!/usr/bin/env sage
"""
C7: Coppersmith Partial-p Factoring (1024-bit RSA, SageMath small_roots).
Tests 45% (below threshold), 50% (boundary), 55%, and 60% of p's MSBs known.
"""

import time
from sage.all import Zmod, PolynomialRing, ZZ, next_prime, set_random_seed

set_random_seed(2026)

def test_fraction(frac, trials=10):
    ok = 0
    t0 = time.time()
    for _ in range(trials):
        p = next_prime(ZZ.random_element(1 << 511, 1 << 512))
        q = next_prime(ZZ.random_element(1 << 511, 1 << 512))
        N = p * q
        unknown_bits = int(512 * (1.0 - frac))
        p_high = (p >> unknown_bits) << unknown_bits
        R = PolynomialRing(Zmod(N), names=('x',))
        x = R.gen()
        f = p_high + x
        roots = f.small_roots(X=1 << unknown_bits, beta=0.45, epsilon=0.02)
        if roots and N % (p_high + ZZ(roots[0])) == 0:
            ok += 1
    ms = (time.time() - t0) * 1000
    print(f"C7 Coppersmith (1024-bit, known={int(frac*100)}% of p): {ok}/{trials} factored ({ms:.1f} ms)")

for frac in (0.45, 0.50, 0.55, 0.60):
    test_fraction(frac, trials=10)
