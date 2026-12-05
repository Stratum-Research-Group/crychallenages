#!/usr/bin/env python3
"""
C8: Hastad Broadcast Attack (e=3, k=3 recipients, 2048-bit moduli, 200 seeds)
plus RSA-OAEP padded negative control (0/200 recovered).
"""

import math
import random
import time
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa


def icbrt(n: int) -> int:
    lo, hi = 0, 1 << ((n.bit_length() + 2) // 3)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid * mid * mid <= n:
            lo = mid
        else:
            hi = mid - 1
    return lo


def crt(remainders: list[int], moduli: list[int]) -> int:
    N = math.prod(moduli)
    total = 0
    for r, m in zip(remainders, moduli):
        Mi = N // m
        total += r * Mi * pow(Mi, -1, m)
    return total % N


def main():
    t0 = time.perf_counter()
    # Generate 3 distinct 2048-bit RSA keys with e=3 (reused across 200 seeded messages)
    keys = [rsa.generate_private_key(public_exponent=3, key_size=2048) for _ in range(3)]
    ns = [k.public_key().public_numbers().n for k in keys]
    pubs = [k.public_key() for k in keys]

    rng = random.Random(2026)
    recovered = 0
    oaep_recovered = 0
    trials = 200

    for i in range(trials):
        m = rng.randrange(1 << 255, 1 << 256)
        cts = [pow(m, 3, n) for n in ns]
        m3 = crt(cts, ns)
        m_rec = icbrt(m3)
        if m_rec == m:
            recovered += 1

        # Negative control: RSA-OAEP padded ciphertexts cannot be recovered via CRT + icbrt
        m_bytes = m.to_bytes(32, "big")
        oaep_cts = [
            int.from_bytes(
                pub.encrypt(m_bytes, padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)),
                "big",
            )
            for pub in pubs
        ]
        m_bad = icbrt(crt(oaep_cts, ns))
        if m_bad == m:
            oaep_recovered += 1

    ms = (time.perf_counter() - t0) * 1000
    assert recovered == trials and oaep_recovered == 0
    print(f"C8 Hastad (e=3, 2048-bit): unpadded={recovered}/{trials}, oaep_ctrl={oaep_recovered}/{trials} ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
