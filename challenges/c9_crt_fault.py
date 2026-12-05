#!/usr/bin/env python3
"""
C9: Bellcore / CRT Fault Attack on 2048-bit RSA-CRT (1,000 signatures)
with verify-before-release negative control (0/1000).
"""

import math
import random
import time
from cryptography.hazmat.primitives.asymmetric import rsa


def main():
    t0 = time.perf_counter()
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    priv = key.private_numbers()
    pub = key.public_key().public_numbers()
    n, e, p, q = pub.n, pub.e, priv.p, priv.q
    dp, dq, qinv = priv.dmp1, priv.dmq1, priv.iqmp

    rng = random.Random(2026)
    trials = 1000
    recovered = 0
    guarded_recovered = 0

    for _ in range(trials):
        m = rng.randrange(2, n - 1)
        sp = pow(m, dp, p)
        sq_fault = pow(m, dq, q) ^ 1  # 1-bit fault in mod-q half
        h = (qinv * (sp - sq_fault)) % p
        s_fault = (sq_fault + h * q) % n

        if pow(s_fault, e, n) != m:
            g = math.gcd(pow(s_fault, e, n) - m, n)
            if g == p:
                recovered += 1

        # Negative control: verify-before-release guard blocks faulty signature
        if pow(s_fault, e, n) == m:
            guarded_recovered += 1

    ms = (time.perf_counter() - t0) * 1000
    assert recovered == trials and guarded_recovered == 0
    print(f"C9 Bellcore CRT Fault (2048-bit): recovered={recovered}/{trials}, guarded_ctrl={guarded_recovered}/{trials} ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
