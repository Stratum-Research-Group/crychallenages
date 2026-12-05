#!/usr/bin/env python3
"""
C22: SHA-256 Hash Length-Extension Attack on H(key || msg) (20 seeded trials).
Includes a from-scratch SHA-256 compression function resumable from a 256-bit state,
plus an HMAC-SHA256 negative control (0/20).
"""

import hashlib
import hmac
import random
import struct
import time

K = [
    0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
    0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
    0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
    0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
    0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2,
]


def _rotr(x: int, n: int) -> int:
    return ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF


def sha256_compress(state: list[int], block: bytes) -> list[int]:
    w = list(struct.unpack(">16I", block)) + [0] * 48
    for i in range(16, 64):
        s0 = _rotr(w[i - 15], 7) ^ _rotr(w[i - 15], 18) ^ (w[i - 15] >> 3)
        s1 = _rotr(w[i - 2], 17) ^ _rotr(w[i - 2], 19) ^ (w[i - 2] >> 10)
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) & 0xFFFFFFFF
    a, b, c, d, e, f, g, h = state
    for i in range(64):
        S1 = _rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25)
        ch = (e & f) ^ ((~e) & g)
        t1 = (h + S1 + ch + K[i] + w[i]) & 0xFFFFFFFF
        S0 = _rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & 0xFFFFFFFF
        h, g, f, e, d, c, b, a = g, f, e, (d + t1) & 0xFFFFFFFF, c, b, a, (t1 + t2) & 0xFFFFFFFF
    return [(s + v) & 0xFFFFFFFF for s, v in zip(state, (a, b, c, d, e, f, g, h))]


def md_pad(msg_len: int) -> bytes:
    rem = (msg_len + 1) % 64
    zeros = (56 - rem) % 64
    return b"\x80" + b"\x00" * zeros + struct.pack(">Q", msg_len * 8)


def sha256_extend(orig_digest: bytes, orig_total_len: int, suffix: bytes) -> tuple[bytes, bytes]:
    state = list(struct.unpack(">8I", orig_digest))
    glue = md_pad(orig_total_len)
    new_total_len = orig_total_len + len(glue) + len(suffix)
    data = suffix + md_pad(new_total_len)
    for i in range(0, len(data), 64):
        state = sha256_compress(state, data[i:i + 64])
    return glue + suffix, struct.pack(">8I", *state)


def main():
    rng = random.Random(2026)
    trials = 20
    ok = 0
    hmac_ok = 0
    t0 = time.perf_counter()
    for _ in range(trials):
        key = rng.randbytes(16)
        msg = b"user=alice&role=guest"
        suffix = b"&role=admin"
        tag = hashlib.sha256(key + msg).digest()
        ext, forged_tag = sha256_extend(tag, len(key) + len(msg), suffix)
        if hashlib.sha256(key + msg + ext).digest() == forged_tag:
            ok += 1
        # Negative control: HMAC-SHA256
        htag = hmac.new(key, msg, hashlib.sha256).digest()
        _, forged_htag = sha256_extend(htag, len(key) + len(msg), suffix)
        if hmac.new(key, msg + ext, hashlib.sha256).digest() == forged_htag:
            hmac_ok += 1
    ms = (time.perf_counter() - t0) * 1000
    assert ok == trials and hmac_ok == 0
    print(f"C22 SHA-256 Length-Extension: {ok}/{trials} forged, hmac_ctrl={hmac_ok}/{trials} ({ms:.2f} ms)")


if __name__ == "__main__":
    main()
