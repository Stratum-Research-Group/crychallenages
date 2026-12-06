#!/usr/bin/env python3
"""
C17: AES-GCM Nonce-Reuse (Joux's Forbidden Attack).
Recovers the GHASH key H in GF(2^128) from two ciphertexts sharing a nonce
and forges a valid authentication tag on a tampered ciphertext.
"""

import os
import time
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

GF_POLY = 0xE1000000000000000000000000000000


def gf_mul(x: int, y: int) -> int:
    z = 0
    for i in range(127, -1, -1):
        if (y >> i) & 1:
            z ^= x
        lsb = x & 1
        x >>= 1
        if lsb:
            x ^= GF_POLY
    return z


def ghash_blocks(aad: bytes, ct: bytes) -> list[int]:
    def pad16(b: bytes) -> bytes:
        return b + b"\x00" * ((-len(b)) % 16)
    data = pad16(aad) + pad16(ct) + (len(aad) * 8).to_bytes(8, "big") + (len(ct) * 8).to_bytes(8, "big")
    return [int.from_bytes(data[i:i + 16], "big") for i in range(0, len(data), 16)]


def eval_ghash(H: int, blocks: list[int]) -> int:
    y = 0
    for b in blocks:
        y = gf_mul(y ^ b, H)
    return y


def main():
    t0 = time.perf_counter()
    key = os.urandom(16)
    nonce = os.urandom(12)
    aes = AESGCM(key)

    pt1 = b"Transfer $0010 to Alice"
    pt2 = b"Transfer $0020 to Bob  "
    out1 = aes.encrypt(nonce, pt1, b"")
    out2 = aes.encrypt(nonce, pt2, b"")
    ct1, tag1 = out1[:-16], int.from_bytes(out1[-16:], "big")
    ct2, tag2 = out2[:-16], int.from_bytes(out2[-16:], "big")

    # For equal-length 2-block ciphertexts: T1 ^ T2 = (C1_0 ^ C2_0)*H^3 ^ (C1_1 ^ C2_1)*H^2
    # Use 1-block ciphertexts for closed-form H^2 = (T1 ^ T2) * (C1 ^ C2)^-1
    pt_a = b"Hello_Alice_0001"
    pt_b = b"Hello_Bob___0002"
    oa = aes.encrypt(nonce, pt_a, b"")
    ob = aes.encrypt(nonce, pt_b, b"")
    ca, ta = oa[:-16], int.from_bytes(oa[-16:], "big")
    cb, tb = ob[:-16], int.from_bytes(ob[-16:], "big")

    ba = ghash_blocks(b"", ca)
    bb = ghash_blocks(b"", cb)
    # ba[0]*H^2 ^ ba[1]*H ^ ta == bb[0]*H^2 ^ bb[1]*H ^ tb  => (ba[0]^bb[0])*H^2 == ta ^ tb
    diff_c = ba[0] ^ bb[0]
    diff_t = ta ^ tb

    # Invert diff_c in GF(2^128) via Fermat's Little Theorem: x^(2^128 - 2)
    def gf_pow(base: int, exp: int) -> int:
        res = 1 << 127  # 1 in GCM bit-order
        b = base
        while exp:
            if exp & 1:
                res = gf_mul(res, b)
            b = gf_mul(b, b)
            exp >>= 1
        return res

    H2 = gf_mul(diff_t, gf_pow(diff_c, (1 << 128) - 2))
    # Square root in GF(2^128): H = H2^(2^127)
    H = H2
    for _ in range(127):
        H = gf_mul(H, H)

    # Forge tag for flipped plaintext
    forged_ct = bytes(x ^ y for x, y in zip(ca, b"\x00" * 15 + b"\x03"))
    Ej0 = ta ^ eval_ghash(H, ba)
    forged_tag = (Ej0 ^ eval_ghash(H, ghash_blocks(b"", forged_ct))).to_bytes(16, "big")
    recovered = aes.decrypt(nonce, forged_ct + forged_tag, b"")
    assert recovered == bytes(x ^ y for x, y in zip(pt_a, b"\x00" * 15 + b"\x03"))
    # Negative control: unique nonces produce distinct Ej0 masks, so reused-nonce forgery fails
    ctrl_ok = 0
    for _ in range(10):
        nonce2 = os.urandom(12)
        _ = aes.encrypt(nonce2, pt_b, b"")
        try:
            aes.decrypt(nonce2, forged_ct + forged_tag, b"")
            ctrl_ok += 1
        except Exception:
            pass
    assert ctrl_ok == 0
    ms = (time.perf_counter() - t0) * 1000
    print(f"C17 AES-GCM Nonce-Reuse: recovered GHASH H & forged valid tag, unique_nonce_ctrl={ctrl_ok}/10 ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
