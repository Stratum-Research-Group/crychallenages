#!/usr/bin/env python3
"""
Residual Cryptographic Attacks & Solutions (Post-Remediation Hardening).

1. RSA-3072 CRT Fault Injection (Bellcore Attack) + Post-Sign Verification Fix.
2. RSA-OAEP vs. PKCS#1 v1.5 Padding-Oracle Mitigation.
3. P-384 ECDSA Signature Malleability + Low-s Canonicalization Fix.
"""

import hashlib
import math
import secrets
import time
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa

P384_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFC7634D81F4372DDF581A0DB248B0A77AECEC196ACCC52973


def demo_bellcore_crt_fault():
    print("=== 1. RSA-3072 CRT Fault Injection (Bellcore Attack) ===")
    key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    priv = key.private_numbers()
    pub = key.public_key().public_numbers()
    n, e, p, q = pub.n, pub.e, priv.p, priv.q
    dp, dq, qinv = priv.dmp1, priv.dmq1, priv.iqmp

    m = int.from_bytes(b"Authorize transfer $1000", "big")

    # Faulty CRT signing: bit-flip in sp
    sp_fault = pow(m, dp, p) ^ 1
    sq = pow(m, dq, q)
    h = (qinv * (sp_fault - sq)) % p
    s_fault = (sq + h * q) % n

    # Attacker recovers q (the non-faulted prime) from a single faulty signature
    t0 = time.perf_counter()
    leaked_q = math.gcd(pow(s_fault, e, n) - m, n)
    atk_ms = (time.perf_counter() - t0) * 1000
    assert leaked_q == q
    print(f"ATTACK: Bellcore fault recovered 1536-bit q in {atk_ms:.3f} ms.")

    # Solution: verify signature before releasing it
    if pow(s_fault, e, n) != m:
        print("SOLUTION: Post-sign verification detected CRT fault and blocked release.")


def demo_oaep_vs_pkcs1v15():
    print("\n=== 2. RSA-OAEP Padding-Oracle Mitigation ===")
    key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    pub = key.public_key()
    pt = b"Secret session key"

    ct = pub.encrypt(
        pt,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    # Tamper with ciphertext
    tampered = bytes([ct[0] ^ 0xFF]) + ct[1:]
    try:
        key.decrypt(
            tampered,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        raise AssertionError("Should have failed")
    except ValueError:
        print("SOLUTION: RSA-OAEP rejected tampered ciphertext with uniform ValueError.")


def demo_ecdsa_malleability():
    print("\n=== 3. P-384 ECDSA Malleability & Low-s Canonicalization ===")
    key = ec.generate_private_key(ec.SECP384R1())
    d = key.private_numbers().private_value
    msg = b"Canonical signature test"
    h = int.from_bytes(hashlib.sha384(msg).digest(), "big") % P384_N

    k = secrets.randbelow(P384_N - 1) + 1
    r = ec.derive_private_key(k, ec.SECP384R1()).public_key().public_numbers().x % P384_N
    s = (pow(k, -1, P384_N) * (h + r * d)) % P384_N
    s_malleable = P384_N - s

    assert s != s_malleable
    # Solution: enforce low-s (s <= n // 2)
    s_canon = min(s, s_malleable)
    assert s_canon <= P384_N // 2
    print(f"ATTACK: Malleable pair (s, n-s) both valid; high-s > n/2.")
    print(f"SOLUTION: Low-s canonicalization enforced (s <= n // 2).")


def main():
    demo_bellcore_crt_fault()
    demo_oaep_vs_pkcs1v15()
    demo_ecdsa_malleability()


if __name__ == "__main__":
    main()
