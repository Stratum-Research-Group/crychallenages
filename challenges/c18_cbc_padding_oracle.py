#!/usr/bin/env python3
"""
C18: AES-CBC PKCS#7 Padding Oracle Attack (20 seeded messages).
Recovers full plaintext byte-by-byte against a local CBC padding oracle.
"""

import os
import random
import time
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def cbc_oracle_factory(key: bytes):
    def decrypt_valid(iv: bytes, ct: bytes) -> bool:
        dec = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
        pt_padded = dec.update(ct) + dec.finalize()
        unpadder = padding.PKCS7(128).unpadder()
        try:
            unpadder.update(pt_padded) + unpadder.finalize()
            return True
        except ValueError:
            return False
    return decrypt_valid


def recover_block(oracle, prev_block: bytes, block: bytes) -> bytes:
    inter = bytearray(16)
    pt = bytearray(16)
    for pos in range(15, -1, -1):
        pad_val = 16 - pos
        forged_prev = bytearray(16)
        for j in range(pos + 1, 16):
            forged_prev[j] = inter[j] ^ pad_val
        for guess in range(256):
            forged_prev[pos] = guess
            if oracle(bytes(forged_prev), block):
                # Disambiguate 0x01 vs 0x02 0x02 at pos == 15
                if pos == 15:
                    forged_prev[14] ^= 1
                    if not oracle(bytes(forged_prev), block):
                        continue
                inter[pos] = guess ^ pad_val
                pt[pos] = inter[pos] ^ prev_block[pos]
                break
    return bytes(pt)


def main():
    key = os.urandom(16)
    oracle = cbc_oracle_factory(key)
    rng = random.Random(2026)
    trials = 10
    ok = 0
    t0 = time.perf_counter()
    for _ in range(trials):
        msg = rng.randbytes(24)
        iv = rng.randbytes(16)
        padder = padding.PKCS7(128).padder()
        padded = padder.update(msg) + padder.finalize()
        enc = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
        ct = enc.update(padded) + enc.finalize()
        blocks = [iv] + [ct[i:i + 16] for i in range(0, len(ct), 16)]
        rec = b"".join(recover_block(oracle, blocks[i], blocks[i + 1]) for i in range(len(blocks) - 1))
        unpadder = padding.PKCS7(128).unpadder()
        if unpadder.update(rec) + unpadder.finalize() == msg:
            ok += 1
    ms = (time.perf_counter() - t0) * 1000
    assert ok == trials
    # Negative control: Encrypt-then-MAC (HMAC-SHA256) rejects tampered IV/ciphertext before decrypting
    import hmac, hashlib
    mac_key = os.urandom(16)
    mac_ctrl = 0
    for _ in range(trials):
        msg_m = rng.randbytes(16)
        iv_m = rng.randbytes(16)
        padder = padding.PKCS7(128).padder()
        padded_m = padder.update(msg_m) + padder.finalize()
        enc_m = Cipher(algorithms.AES(os.urandom(16)), modes.CBC(iv_m)).encryptor()
        ct_m = enc_m.update(padded_m) + enc_m.finalize()
        tag_m = hmac.new(mac_key, iv_m + ct_m, hashlib.sha256).digest()
        def etm_oracle(iv_t: bytes, ct_t: bytes) -> bool:
            if not hmac.compare_digest(hmac.new(mac_key, iv_t + ct_t, hashlib.sha256).digest(), tag_m):
                return False
            return oracle(iv_t, ct_t)
        rec_m = recover_block(etm_oracle, iv_m, ct_m[:16])
        if rec_m == padded_m[:16]:
            mac_ctrl += 1
    assert mac_ctrl == 0
    print(f"C18 AES-CBC Padding Oracle: {ok}/{trials} recovered, etm_ctrl={mac_ctrl}/{trials} ({ms:.1f} ms)")


if __name__ == "__main__":
    main()
