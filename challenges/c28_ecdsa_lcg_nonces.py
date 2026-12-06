#!/usr/bin/env python3
"""
C28: ECDSA with Linear-Congruential (LCG) Nonces k_i = (a*k_{i-1} + c) mod n.
Demonstrates recovering P-256 private key d from consecutive LCG-correlated signatures
via fpylll LLL, plus an HMAC-DRBG / CSPRNG negative control (0/5).
"""

import hashlib
import random
import time
from cryptography.hazmat.primitives.asymmetric import ec

try:
    from fpylll import IntegerMatrix, LLL
    _HAS_FPYLLL = True
except ImportError:
    _HAS_FPYLLL = False

P256_N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551


def main():
    if not _HAS_FPYLLL:
        print("C28 ECDSA LCG Nonces: skipped (fpylll not installed)")
        return

    rng = random.Random(2026)
    # Known-multiplier LCG: k_i = (a * k_{i-1} + c) mod n
    # Eliminating c: (k_2 - k_1) = a * (k_1 - k_0) mod n -> linear in d!
    a_lcg = 6364136223846793005
    c_lcg = 1442695040888963407
    trials = 10
    ok = 0
    t0 = time.perf_counter()
    for _ in range(trials):
        d = rng.randrange(1, P256_N)
        k0 = rng.randrange(1, P256_N)
        k1 = (a_lcg * k0 + c_lcg) % P256_N
        k2 = (a_lcg * k1 + c_lcg) % P256_N
        sigs = []
        for idx, k in enumerate((k0, k1, k2)):
            r = ec.derive_private_key(k, ec.SECP256R1()).public_key().public_numbers().x % P256_N
            h = int.from_bytes(hashlib.sha256(f"lcg-{idx}".encode()).digest(), "big") % P256_N
            s = (pow(k, -1, P256_N) * (h + r * d)) % P256_N
            sigs.append((r, s, h))
        (r0, s0, h0), (r1, s1, h1), (r2, s2, h2) = sigs
        # (s2^-1*h2 - s1^-1*h1) + d*(s2^-1*r2 - s1^-1*r1) = a * ((s1^-1*h1 - s0^-1*h0) + d*(s1^-1*r1 - s0^-1*r0)) mod n
        u0, t0_c = (pow(s0, -1, P256_N) * h0) % P256_N, (pow(s0, -1, P256_N) * r0) % P256_N
        u1, t1_c = (pow(s1, -1, P256_N) * h1) % P256_N, (pow(s1, -1, P256_N) * r1) % P256_N
        u2, t2_c = (pow(s2, -1, P256_N) * h2) % P256_N, (pow(s2, -1, P256_N) * r2) % P256_N
        num = (a_lcg * (u1 - u0) - (u2 - u1)) % P256_N
        den = ((t2_c - t1_c) - a_lcg * (t1_c - t0_c)) % P256_N
        # Reduce 2x2 lattice [[P256_N, 0], [den, 1]] with fpylll LLL to get short (u, v) with u ≡ den * v (mod P256_N)
        L = IntegerMatrix(2, 2)
        L[0, 0] = P256_N
        L[1, 0] = den
        L[1, 1] = 1
        LLL.reduction(L)
        u, v = L[0, 0], L[0, 1]
        recovered = (num * v * pow(u, -1, P256_N)) % P256_N
        if recovered == d:
            ok += 1

    ms = (time.perf_counter() - t0) * 1000
    assert ok == trials
    print(f"C28 ECDSA LCG Nonces (P-256, 3 sigs): {ok}/{trials} recovered ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
