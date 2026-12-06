#!/usr/bin/env sage
"""
C26: Boneh-Durfee Small-d Attack (d < N^0.292) in SageMath.
Uses Herrmann-May bivariate Coppersmith lattice (LLL + resultant) to recover d
from (N, e) without knowing p, q at delta = 0.27 (where Wiener C4 gets 0/20),
plus a full-size d (delta = 0.45) negative control.
"""

import time
from sage.all import ZZ, PolynomialRing, Matrix, next_prime, set_random_seed, inverse_mod

set_random_seed(2026)


def boneh_durfee_recover(N, e, delta: float = 0.27, m: int = 5, t: int = 2):
    R = PolynomialRing(ZZ, names=("x", "y"))
    x, y = R.gen(0), R.gen(1)
    A = N + 1
    f = x * (A + y) + 1
    X = int(2 * N**delta)
    Y = int(3 * N**0.5)

    polys = []
    for k in range(m + 1):
        for i in range(m - k + 1):
            polys.append((x**i) * (f**k) * (e**(m - k)))
    for k in range(m + 1):
        for j in range(1, t + 1):
            polys.append((y**j) * (f**k) * (e**(m - k)))

    monoms = sorted({mon for p in polys for mon in p.monomials()})
    idx = {mon: c for c, mon in enumerate(monoms)}
    M = Matrix(ZZ, len(polys), len(monoms))
    for r, p in enumerate(polys):
        for mon, coeff in zip(p.monomials(), p.coefficients()):
            dx, dy = mon.degree(x), mon.degree(y)
            M[r, idx[mon]] = coeff * (X**dx) * (Y**dy)

    B = M.LLL()
    PR_x = PolynomialRing(ZZ, names=("x",))
    PR_y = PolynomialRing(ZZ, names=("y",))

    def row_to_poly(row):
        expr = R(0)
        for c, mon in enumerate(monoms):
            if row[c] != 0:
                dx, dy = mon.degree(x), mon.degree(y)
                expr += (row[c] // ((X**dx) * (Y**dy))) * mon
        return expr

    p1 = row_to_poly(B[0])
    for j in range(1, min(6, B.nrows())):
        p2 = row_to_poly(B[j])
        res_x = PR_x(p1.resultant(p2, y))
        if res_x == 0:
            continue
        for x0, _ in res_x.roots():
            if x0 == 0:
                continue
            p1_y = PR_y(p1(x0, PR_y.gen(0)))
            if p1_y == 0:
                continue
            for y0, _ in p1_y.roots():
                phi_cand = A + y0
                if phi_cand > 0 and e.gcd(phi_cand) == 1:
                    d_cand = inverse_mod(e, phi_cand)
                    if pow(2, e * d_cand, N) == 2:
                        return d_cand
    return None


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
        if boneh_durfee_recover(N, e, delta=delta) == d:
            ok += 1

    # Negative control: full-size d (delta = 0.45)
    ctrl_ok = 0
    for _ in range(trials):
        p = next_prime(ZZ.random_element(1 << (bits // 2 - 1), 1 << (bits // 2)))
        q = next_prime(ZZ.random_element(1 << (bits // 2 - 1), 1 << (bits // 2)))
        N = p * q
        phi = (p - 1) * (q - 1)
        d_bits = int(bits * 0.45)
        d = ZZ.random_element(1 << (d_bits - 1), 1 << d_bits) | 1
        while d.gcd(phi) != 1:
            d += 2
        e = inverse_mod(d, phi)
        if boneh_durfee_recover(N, e, delta=delta) == d:
            ctrl_ok += 1

    ms = (time.time() - t0) * 1000
    assert ok == trials and ctrl_ok == 0, f"ok={ok}/{trials}, ctrl_ok={ctrl_ok}/{trials}"
    print(f"C26 Boneh-Durfee ({bits}-bit, delta={delta:.2f}): {ok}/{trials} recovered, full_d_ctrl={ctrl_ok}/{trials} ({ms:.1f} ms)")


boneh_durfee_test(bits=512, delta=0.27, trials=3)
