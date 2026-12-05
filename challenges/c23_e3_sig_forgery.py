#!/usr/bin/env python3
"""
C23: Bleichenbacher e=3 Signature Forgery (Lax PKCS#1 v1.5 Verifier, 2048-bit).
Forges a valid-looking signature for a lax verifier that ignores trailing bytes,
while the strict cryptography verifier rejects 100% (0/20).
"""

import hashlib
import time
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

SHA256_ASN1 = bytes.fromhex("3031300d060960864801650304020105000420")


def icbrt_ceil(n: int) -> int:
    lo, hi = 0, 1 << ((n.bit_length() + 2) // 3)
    while lo < hi:
        mid = (lo + hi) // 2
        if mid * mid * mid >= n:
            hi = mid
        else:
            lo = mid + 1
    return lo


def lax_verify(sig_int: int, e: int, n: int, msg: bytes) -> bool:
    em = pow(sig_int, e, n).to_bytes(256, "big")
    if not em.startswith(b"\x00\x01\xff"):
        return False
    idx = em.find(b"\x00", 3)
    if idx == -1:
        return False
    digest = hashlib.sha256(msg).digest()
    return em[idx + 1:].startswith(SHA256_ASN1 + digest)


def main():
    t0 = time.perf_counter()
    key = rsa.generate_private_key(public_exponent=3, key_size=2048)
    pub = key.public_key()
    n = pub.public_numbers().n

    trials = 20
    lax_ok = 0
    strict_ok = 0
    for i in range(trials):
        msg = f"Forge e=3 #{i}".encode()
        digest = hashlib.sha256(msg).digest()
        prefix = b"\x00\x01\xff\xff\xff\xff\x00" + SHA256_ASN1 + digest
        target = int.from_bytes(prefix + b"\x00" * (256 - len(prefix)), "big")
        sig_int = icbrt_ceil(target)
        if lax_verify(sig_int, 3, n, msg):
            lax_ok += 1
        try:
            pub.verify(sig_int.to_bytes(256, "big"), msg, padding.PKCS1v15(), hashes.SHA256())
            strict_ok += 1
        except InvalidSignature:
            pass

    ms = (time.perf_counter() - t0) * 1000
    assert lax_ok == trials and strict_ok == 0
    print(f"C23 e=3 Sig Forgery (2048-bit): lax={lax_ok}/{trials}, strict_ctrl={strict_ok}/{trials} ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
