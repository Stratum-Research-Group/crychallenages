#!/usr/bin/env python3
"""
C15: Pohlig-Hellman Discrete Log on Smooth-Order Multiplicative Group (50 seeded trials).
Recovers x from g^x = h (mod p) when p - 1 factors into small primes.
"""

import math
import random
import time


def bsgs(g: int, h: int, p: int, order: int, max_steps: int | None = None) -> int:
    m = math.isqrt(order) + 1
    if max_steps is not None:
        m = min(m, max_steps)
    table = {}
    cur = 1
    for j in range(m):
        table[cur] = j
        cur = (cur * g) % p
    factor = pow(pow(g, m, p), -1, p)
    gamma = h
    for i in range(m):
        if gamma in table:
            return i * m + table[gamma]
        gamma = (gamma * factor) % p
    raise ValueError("BSGS failed")


def pohlig_hellman(g: int, h: int, p: int, factors: list[tuple[int, int]], max_steps: int | None = None) -> int:
    order = p - 1
    rems, mods = [], []
    for q, e in factors:
        pe = q ** e
        gi = pow(g, order // pe, p)
        hi = pow(h, order // pe, p)
        rems.append(bsgs(gi, hi, p, pe, max_steps=max_steps))
        mods.append(pe)
    # CRT
    x = 0
    for r, m in zip(rems, mods):
        Mi = order // m
        x += r * Mi * pow(Mi, -1, m)
    return x % order


def main():
    # Smooth prime p = 1 + 2 * 3 * 5 * 7 * 11 * 13 * 17 * 19 * 23 * 29 * 31 * 37 * 41 * 43
    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43]
    base = math.prod(primes)
    k = 1
    while not all(pow(a, k * base, k * base + 1) == 1 for a in (2, 3, 5, 7)):
        k += 1
    p = k * base + 1
    factors = [(q, 1) for q in primes]
    if k > 1:
        # factor small k
        tmp = k
        for d in range(2, tmp + 1):
            if tmp % d == 0:
                cnt = 0
                while tmp % d == 0:
                    tmp //= d
                    cnt += 1
                factors = [(q, e + cnt if q == d else e) for q, e in factors]
                if all(q != d for q, _ in factors):
                    factors.append((d, cnt))
    g = 2
    rng = random.Random(2026)
    trials = 50
    ok = 0
    t0 = time.perf_counter()
    for _ in range(trials):
        x = rng.randrange(1, p - 1)
        h = pow(g, x, p)
        if pohlig_hellman(g, h, p, factors) == x:
            ok += 1
    ms = (time.perf_counter() - t0) * 1000
    assert ok == trials
    # Negative control: run Pohlig-Hellman on safe prime p_safe = 2*q_safe + 1 with BSGS capped at 1000 steps
    q_safe = 1000000007
    p_safe = 2 * q_safe + 1
    ctrl_ok = 0
    for _ in range(trials):
        x_s = rng.randrange(1, q_safe)
        h_s = pow(2, x_s, p_safe)
        try:
            if pohlig_hellman(2, h_s, p_safe, [(2, 1), (q_safe, 1)], max_steps=1000) == x_s:
                ctrl_ok += 1
        except ValueError:
            pass
    assert ctrl_ok == 0
    print(f"C15 Pohlig-Hellman ({p.bit_length()}-bit smooth p): {ok}/{trials} recovered, safeprime_ctrl={ctrl_ok}/{trials} ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
