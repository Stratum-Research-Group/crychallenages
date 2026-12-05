#!/usr/bin/env python3
"""
C6: ECDSA Nonce Reuse on P-256 and P-384 (1,000 pairs per curve + 1,000 negative controls).
Closed-form recovery verified against the real public key.
"""

import hashlib
import random
import time
from cryptography.hazmat.primitives.asymmetric import ec

CURVES = {
    "P-256": (ec.SECP256R1(), 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551),
    "P-384": (ec.SECP384R1(), 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFC7634D81F4372DDF581A0DB248B0A77AECEC196ACCC52973),
}


def run_curve(name: str, curve, n: int, pairs: int = 1000, seed: int = 42) -> dict:
    rng = random.Random(seed)
    t0 = time.perf_counter()
    recovered = 0
    neg_recovered = 0

    for i in range(pairs):
        d = rng.randrange(1, n)
        pub_nums = ec.derive_private_key(d, curve).public_key().public_numbers()
        k = rng.randrange(1, n)
        r = ec.derive_private_key(k, curve).public_key().public_numbers().x % n
        h1 = int.from_bytes(hashlib.sha256(f"m1-{i}".encode()).digest(), "big") % n
        h2 = int.from_bytes(hashlib.sha256(f"m2-{i}".encode()).digest(), "big") % n
        s1 = (pow(k, -1, n) * (h1 + r * d)) % n
        s2 = (pow(k, -1, n) * (h2 + r * d)) % n

        # Closed-form nonce-reuse recovery
        k_rec = ((h1 - h2) * pow((s1 - s2) % n, -1, n)) % n
        d_rec = ((s1 * k_rec - h1) * pow(r, -1, n)) % n
        if ec.derive_private_key(d_rec, curve).public_key().public_numbers() == pub_nums:
            recovered += 1

        # Negative control: distinct k2 != k
        k2 = rng.randrange(1, n)
        r2 = ec.derive_private_key(k2, curve).public_key().public_numbers().x % n
        s2_neg = (pow(k2, -1, n) * (h2 + r2 * d)) % n
        if (s1 - s2_neg) % n != 0:
            k_bad = ((h1 - h2) * pow((s1 - s2_neg) % n, -1, n)) % n
            d_bad = ((s1 * k_bad - h1) * pow(r, -1, n)) % n
            if d_bad != 0 and ec.derive_private_key(d_bad, curve).public_key().public_numbers() == pub_nums:
                neg_recovered += 1

    ms = (time.perf_counter() - t0) * 1000
    assert recovered == pairs and neg_recovered == 0
    return {"curve": name, "recovered": f"{recovered}/{pairs}", "neg_ctrl": f"{neg_recovered}/{pairs}", "time_ms": round(ms, 1)}


def main():
    for name, (curve, n) in CURVES.items():
        res = run_curve(name, curve, n, pairs=1000, seed=42)
        print(f"C6 {res['curve']}: recovered={res['recovered']}, neg_ctrl={res['neg_ctrl']} ({res['time_ms']} ms)")


if __name__ == "__main__":
    main()
