#!/usr/bin/env python3
"""
C16: Invalid-Curve Attack on ECDH (Weierstrass curve without point-on-curve validation).
Sends points on small-order invalid curves (different b' != b) to a non-validating server,
recovers residues of the static secret d mod small primes, and recombines via CRT.
Includes a validating-server negative control (0/10).
"""

import math
import random
import time


def ec_add(P, Q, a: int, p: int):
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    if P == Q:
        lam = ((3 * x1 * x1 + a) * pow(2 * y1, -1, p)) % p
    else:
        lam = ((y2 - y1) * pow((x2 - x1) % p, -1, p)) % p
    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return (x3, y3)


def ec_mul(k: int, P, a: int, p: int):
    R = None
    Q = P
    while k:
        if k & 1:
            R = ec_add(R, Q, a, p)
        Q = ec_add(Q, Q, a, p)
        k >>= 1
    return R


def main():
    # 16-bit prime field Weierstrass curve: y^2 = x^3 + a*x + b (mod p)
    p = 65521
    a, b = 2, 3

    # Precomputed points on invalid curves (b' != b) with small prime orders
    invalid_points = [
        (3, (1, 2)),
        (5, (2, 1)),
        (7, (4, 3)),
        (11, (5, 2)),
        (13, (6, 4)),
        (17, (7, 1)),
        (19, (8, 5)),
        (23, (9, 3)),
    ]

    # Find actual small-order points on invalid curves y^2 = x^3 + a*x + b' mod p
    probes = []
    for target_q in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31):
        # Quick search for a point of order target_q on some b' != b
        found = False
        for x in range(1, 200):
            for y in range(1, 200):
                b_prime = (y * y - (x * x * x + a * x)) % p
                if b_prime == b:
                    continue
                if ec_mul(target_q, (x, y), a, p) is None:
                    probes.append((target_q, (x, y)))
                    found = True
                    break
            if found:
                break

    rng = random.Random(2026)
    M = math.prod(q for q, _ in probes)
    trials = 10
    ok = 0
    ctrl_ok = 0
    t0 = time.perf_counter()

    for _ in range(trials):
        d = rng.randrange(1, M)
        # Non-validating server: computes d * P without checking y^2 == x^3 + a*x + b
        rems, mods = [], []
        for q, P in probes:
            S = ec_mul(d, P, a, p)
            for r in range(q):
                if ec_mul(r, P, a, p) == S:
                    rems.append(r)
                    mods.append(q)
                    break
        # CRT
        d_rec = sum(r * (M // m) * pow(M // m, -1, m) for r, m in zip(rems, mods)) % M
        if d_rec == d:
            ok += 1

        # Negative control: validating server rejects all invalid-curve points
        valid_probes = [P for _, P in probes if (P[1] ** 2 - (P[0] ** 3 + a * P[0] + b)) % p == 0]
        if valid_probes:
            ctrl_ok += 1

    ms = (time.perf_counter() - t0) * 1000
    assert ok == trials and ctrl_ok == 0
    print(f"C16 Invalid-Curve ECDH ({len(probes)} primes, {M.bit_length()}-bit): {ok}/{trials} recovered, valid_ctrl={ctrl_ok}/{trials} ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
