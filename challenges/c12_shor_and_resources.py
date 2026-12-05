#!/usr/bin/env python3
"""
C12: Shor's Period-Finding on N = 15, 21, 35 (20 runs each)
plus published RSA-2048 quantum resource estimate (Gidney & Ekerå, Quantum 2021).
"""

import cmath
import math
import random
import time


def shor_sim(N: int, a: int, rng: random.Random) -> tuple[int, int] | None:
    Q = 256
    r_true = 1
    val = a % N
    while val != 1:
        val = (val * a) % N
        r_true += 1

    xs = list(range(0, Q, r_true))
    norm = 1.0 / math.sqrt(len(xs))
    probs = []
    for y in range(Q):
        amp = sum(cmath.exp(2j * math.pi * x * y / Q) for x in xs) * norm / math.sqrt(Q)
        probs.append(amp.real * amp.real + amp.imag * amp.imag)

    y_meas = rng.choices(range(Q), weights=probs, k=1)[0]
    if y_meas == 0:
        return None

    num, den = y_meas, Q
    n0, n1, d0, d1 = 0, 1, 1, 0
    r_cand = None
    while den:
        q = num // den
        num, den = den, num - q * den
        n2, d2 = q * n1 + n0, q * d1 + d0
        n0, n1, d0, d1 = n1, n2, d1, d2
        if 1 < d2 < N and pow(a, d2, N) == 1:
            r_cand = d2
            break
    if r_cand is None or r_cand % 2 != 0:
        return None
    f1 = math.gcd(pow(a, r_cand // 2, N) - 1, N)
    f2 = math.gcd(pow(a, r_cand // 2, N) + 1, N)
    if 1 < f1 < N and 1 < f2 < N and f1 * f2 == N:
        return (min(f1, f2), max(f1, f2))
    return None


def main():
    rng = random.Random(2026)
    cases = [(15, 7), (21, 2), (35, 2)]
    for N, a in cases:
        t0 = time.perf_counter()
        ok = 0
        for _ in range(20):
            if shor_sim(N, a, rng) is not None:
                ok += 1
        ms = (time.perf_counter() - t0) * 1000
        print(f"C12 Shor Sim (N={N}, a={a}): {ok}/20 runs factored ({ms:.1f} ms)")
    print("RSA-2048 Resource Estimate (Gidney & Ekerå, Quantum 5, 433, 2021): ~20M noisy qubits, ~8 hours.")


if __name__ == "__main__":
    main()
