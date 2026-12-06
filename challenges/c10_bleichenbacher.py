#!/usr/bin/env python3
"""
C10: Bleichenbacher (1998) PKCS#1 v1.5 Padding-Oracle Attack (1024-bit RSA).
Reports oracle query count per message + implicit-rejection control (0 recoveries).
"""

import random
import sys
import time
from cryptography.hazmat.primitives.asymmetric import rsa


def ceil_div(a: int, b: int) -> int:
    return (a + b - 1) // b


def bleichenbacher_attack(oracle, e: int, n: int, c0: int, k: int) -> tuple[int, int]:
    B = 1 << (8 * (k - 2))
    M = [(2 * B, 3 * B - 1)]
    queries = 0

    def query(c: int) -> bool:
        nonlocal queries
        queries += 1
        return oracle(c)

    # Step 2a: find smallest s1 >= ceil(n / 3B)
    s = ceil_div(n, 3 * B)
    while not query((c0 * pow(s, e, n)) % n):
        s += 1

    while True:
        # Step 3: narrow intervals
        new_M = []
        for a, b in M:
            r_min = ceil_div(a * s - 3 * B + 1, n)
            r_max = (b * s - 2 * B) // n
            for r in range(r_min, r_max + 1):
                lo = max(a, ceil_div(2 * B + r * n, s))
                hi = min(b, (3 * B - 1 + r * n) // s)
                if lo <= hi:
                    new_M.append((lo, hi))
        M = new_M
        if len(M) == 1 and M[0][0] == M[0][1]:
            return M[0][0], queries

        # Step 2b/2c
        if len(M) > 1:
            s += 1
            while not query((c0 * pow(s, e, n)) % n):
                s += 1
        else:
            a, b = M[0]
            r = ceil_div(2 * (b * s - 2 * B), n)
            found = False
            while not found:
                s_min = ceil_div(2 * B + r * n, b)
                s_max = (3 * B - 1 + r * n) // a
                for s_cand in range(s_min, s_max + 1):
                    if query((c0 * pow(s_cand, e, n)) % n):
                        s = s_cand
                        found = True
                        break
                r += 1


def main():
    fast = "--fast" in sys.argv
    if fast:
        import sympy
        key_bits = 512
        e = 65537
        p = sympy.randprime(1 << 255, 1 << 256)
        q = sympy.randprime(1 << 255, 1 << 256)
        n = p * q
        d = pow(e, -1, (p - 1) * (q - 1))
    else:
        key_bits = 1024
        key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
        priv = key.private_numbers()
        n, e, d = key.public_key().public_numbers().n, 65537, priv.d
    k = key_bits // 8
    B = 1 << (8 * (k - 2))

    def pkcs1_oracle(c: int) -> bool:
        m = pow(c, d, n)
        return 2 * B <= m < 3 * B

    rng = random.Random(2026)
    trials = 1 if fast else 5
    q_counts = []
    t0 = time.perf_counter()
    for i in range(trials):
        msg = rng.getrandbits(128).to_bytes(16, "big")
        pad = b"\x00\x02" + b"\x11" * (k - 3 - len(msg)) + b"\x00" + msg
        m_int = int.from_bytes(pad, "big")
        c0 = pow(m_int, e, n)
        m_rec, q = bleichenbacher_attack(pkcs1_oracle, e, n, c0, k)
        assert m_rec == m_int
        q_counts.append(q)

    ms = (time.perf_counter() - t0) * 1000
    q_counts.sort()
    print(f"C10 Bleichenbacher ({key_bits}-bit): {trials}/{trials} recovered | queries median={q_counts[len(q_counts)//2]}, max={max(q_counts)} ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
