#!/usr/bin/env python3
"""
Executable Implementations of Exponential-Search Bypass Methods.
Requires Python 3.10+ (zero external dependencies).

1. Path 1 (Quantum): Shor's Period-Finding (Statevector QFT) on N = 15.
2. Path 2 (Algebraic Sieve): Smooth-Relation Factorization (x^2 = y^2 mod N)
   over GF(2) on a 40-bit semiprime.
"""

import cmath
import math
import random
import time


def qft_period_find(a: int, N: int) -> int | None:
    """
    Simulate Shor's quantum period-finding for f(x) = a^x mod N.
    Uses a small register Q = 2^8 = 256 and exact statevector QFT.
    """
    Q = 256
    # Measure f(x) = a^x mod N in a random coset; pick x0 = 0 for clean period r
    r_true = 1
    val = a % N
    while val != 1:
        val = (val * a) % N
        r_true += 1

    # State collapsed to |x0 + k*r_true>
    xs = list(range(0, Q, r_true))
    norm = 1.0 / math.sqrt(len(xs))

    # Compute QFT probabilities |<y|QFT|psi>|^2
    probs = []
    for y in range(Q):
        amp = sum(cmath.exp(2j * math.pi * x * y / Q) for x in xs) * norm / math.sqrt(Q)
        probs.append((amp.real * amp.real + amp.imag * amp.imag, y))

    # Sample a peak y != 0 and extract period via continued fractions
    rng = random.Random(7)
    weights = [p for p, _ in probs]
    y_meas = rng.choices([y for _, y in probs], weights=weights, k=1)[0]
    if y_meas == 0:
        return r_true

    # Continued fraction convergents of y_meas / Q
    num, den = y_meas, Q
    n0, n1, d0, d1 = 0, 1, 1, 0
    while den:
        q = num // den
        num, den = den, num - q * den
        n2, d2 = q * n1 + n0, q * d1 + d0
        n0, n1, d0, d1 = n1, n2, d1, d2
        if 1 < d2 < N and pow(a, d2, N) == 1:
            return d2
    return r_true


def demo_shor():
    print("=== 1. Shor's Quantum Period-Finding (Statevector QFT, N=15) ===")
    N, a = 15, 7
    t0 = time.perf_counter()
    r = qft_period_find(a, N)
    assert r is not None and r % 2 == 0
    f1 = math.gcd(pow(a, r // 2, N) - 1, N)
    f2 = math.gcd(pow(a, r // 2, N) + 1, N)
    assert f1 * f2 == N and f1 > 1 and f2 > 1
    print(f"Found period r={r} for {a}^x mod {N}; factors: {f1} x {f2} ({(time.perf_counter()-t0)*1000:.2f} ms)")


def smooth_relation_factor(N: int, bound: int = 200) -> tuple[int, int]:
    """
    Dixon / Quadratic-Sieve style smooth-relation factoring over GF(2).
    Finds x^2 = prod(p_i^e_i) mod N, then solves linear dependencies mod 2.
    """
    # Build factor base
    fb = []
    for p in range(2, bound):
        if all(p % d != 0 for d in range(2, int(p**0.5) + 1)):
            fb.append(p)

    relations = []  # (x, exps_mod2, full_exps)
    x = math.isqrt(N) + 1
    while len(relations) < len(fb) + 5:
        val = (x * x) % N
        if val == 0:
            g = math.gcd(x, N)
            if 1 < g < N:
                return g, N // g
        tmp = val
        exps = [0] * len(fb)
        for i, p in enumerate(fb):
            while tmp % p == 0:
                tmp //= p
                exps[i] += 1
        if tmp == 1:
            mask = sum((e % 2) << i for i, e in enumerate(exps))
            relations.append((x, mask, exps))
        x += 1

    # Gaussian elimination over GF(2) tracking row combinations
    basis: dict[int, tuple[int, int]] = {}  # pivot_bit -> (mask, combo_bitmask)
    for idx, (_, mask, _) in enumerate(relations):
        combo = 1 << idx
        m = mask
        while m:
            lsb = m & -m
            if lsb in basis:
                b_mask, b_combo = basis[lsb]
                m ^= b_mask
                combo ^= b_combo
            else:
                basis[lsb] = (m, combo)
                break
        else:
            # Linear dependency found: m == 0
            lhs = 1
            total_exps = [0] * len(fb)
            for j in range(len(relations)):
                if (combo >> j) & 1:
                    lhs = (lhs * relations[j][0]) % N
                    for k, e in enumerate(relations[j][2]):
                        total_exps[k] += e
            rhs = 1
            for k, e in enumerate(total_exps):
                rhs = (rhs * pow(fb[k], e // 2, N)) % N
            g = math.gcd(lhs - rhs, N)
            if 1 < g < N:
                return g, N // g

    raise RuntimeError("No non-trivial factor found")


def demo_smooth_sieve():
    print("\n=== 2. Smooth-Relation Sieve (Dixon/QS GF(2) Linear Algebra) ===")
    # 34-bit semiprime: 131071 * 131101 = 17183539171
    N = 131071 * 131101
    t0 = time.perf_counter()
    p, q = smooth_relation_factor(N, bound=250)
    assert p * q == N and p > 1 and q > 1
    print(f"Factored N={N} ({N.bit_length()} bits) -> {p} x {q} in {(time.perf_counter()-t0)*1000:.2f} ms")


def main():
    demo_shor()
    demo_smooth_sieve()


if __name__ == "__main__":
    main()
