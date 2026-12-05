#!/usr/bin/env python3
"""Python ctypes wrapper for libcrypto_kernels.so."""

import ctypes
from pathlib import Path

_LIB_PATH = Path(__file__).with_name("libcrypto_kernels.so")
_lib = ctypes.CDLL(str(_LIB_PATH))

_lib.c_pow_mod64_ct.argtypes = [ctypes.c_uint64, ctypes.c_uint64, ctypes.c_uint64]
_lib.c_pow_mod64_ct.restype = ctypes.c_uint64

_lib.c_tonelli_shanks.argtypes = [ctypes.c_uint64, ctypes.c_uint64]
_lib.c_tonelli_shanks.restype = ctypes.c_uint64

_lib.c_rsa_crt_decrypt_verified.argtypes = [ctypes.c_uint64] * 7
_lib.c_rsa_crt_decrypt_verified.restype = ctypes.c_uint64


def pow_mod64_ct(base: int, exp: int, mod: int) -> int:
    return _lib.c_pow_mod64_ct(base, exp, mod)


def tonelli_shanks(n: int, p: int) -> int:
    return _lib.c_tonelli_shanks(n, p)


def rsa_crt_decrypt_verified(ct: int, p: int, q: int, dp: int, dq: int, qinv: int, e: int) -> int:
    return _lib.c_rsa_crt_decrypt_verified(ct, p, q, dp, dq, qinv, e)


if __name__ == "__main__":
    assert pow_mod64_ct(7, 4, 15) == 1
    assert tonelli_shanks(10, 13) in (6, 7)
    p, q, e = 1000000007, 1000000009, 65537
    dp, dq, qinv = pow(e, -1, p - 1), pow(e, -1, q - 1), pow(q, -1, p)
    pt = 0x43525950
    ct = pow_mod64_ct(pt, e, p * q)
    assert rsa_crt_decrypt_verified(ct, p, q, dp, dq, qinv, e) == pt
    assert rsa_crt_decrypt_verified(ct, p, q, dp ^ 1, dq, qinv, e) == 0
    print("SUCCESS: Python ctypes bindings (valid decrypt + fault guard) verified.")
