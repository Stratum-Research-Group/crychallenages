"""ML-KEM input validation, FIPS 203 sec 7.2 (encapsulation key check) and
sec 7.3 (decapsulation input check). Pure Python, no dependencies.

Validated against the NIST ACVP ML-KEM-encapDecap-FIPS203 key-check groups
(encapsulationKeyCheck / decapsulationKeyCheck) by test_standards_extended_acvp.py.
"""
import hashlib

Q = 3329
# k -> (du, dv) from FIPS 203 Table 3
_PARAMS = {2: (10, 4), 3: (10, 4), 4: (11, 5)}


def _modulus_ok(data):
    """True iff ByteEncode12(ByteDecode12(data)) == data (FIPS 203 eq 7.1):
    every 12-bit little-endian coefficient pair is in [0, q-1]."""
    if len(data) % 3:
        return False
    for i in range(0, len(data), 3):
        b0, b1, b2 = data[i], data[i + 1], data[i + 2]
        d1 = b0 + 256 * (b1 & 0x0F)
        d2 = (b1 >> 4) + 16 * b2
        if d1 >= Q or d2 >= Q:
            return False
    return True


def check_ek(ek, k):
    """FIPS 203 sec 7.2: type check + modulus check on a candidate ML-KEM-k
    encapsulation key. k in {2,3,4} for ML-KEM-512/768/1024."""
    if not isinstance(ek, (bytes, bytearray)) or len(ek) != 384 * k + 32:
        return False
    return _modulus_ok(bytes(ek[:384 * k]))


def check_dk(dk, k):
    """FIPS 203 sec 7.3: type check + hash check on a candidate decapsulation
    key. (sec 7.3 has no modulus check on the embedded ek.)"""
    if not isinstance(dk, (bytes, bytearray)) or len(dk) != 768 * k + 96:
        return False
    dk = bytes(dk)
    embedded_ek = dk[384 * k:768 * k + 32]
    return hashlib.sha3_256(embedded_ek).digest() == dk[768 * k + 32:768 * k + 64]


def check_ciphertext(c, k):
    """FIPS 203 sec 7.3: ciphertext type check, run before every Decaps."""
    du, dv = _PARAMS[k]
    return isinstance(c, (bytes, bytearray)) and len(c) == 32 * (du * k + dv)
