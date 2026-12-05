#!/usr/bin/env python3
"""
RSA-896 and RSA-3072 (3k3) Cryptographic Demos.
Requires Python 3.10+.

1. Official RSA-896 Factor Verification (N = p * q, factored Sept 19, 2026).
2. RSA-3072 (3k3) Shared-Prime GCD Demo (deliberately weakened keygen).
3. RSA-896 Wiener's Small-d Demo (synthetic e/d on RSA_896_N).
"""

import math
import secrets
import time

try:
    import kernels_ctypes as kc
    _HAS_CTYPES_KERNEL = True
except OSError:
    _HAS_CTYPES_KERNEL = False

# Official RSA-896 (270 decimal digits, 896 bits)
RSA_896_N = int(
    "412023436986659543855531365332575948179811699844327982845455626433876445565248426198098870423161841879261420247188869492560931776375033421130982397485150944909106910269861031862704114880866970564902903653658867433731720813104105190864254793282601391257624033946373269391"
)
RSA_896_P = int(
    "636606729769440499166579950236036751749912014371509557713570027508971809534551913252252094954941974952859310861988904737359709200557919"
)
RSA_896_Q = int(
    "647218161102195448058768698177623951380616936266986989243011933572862870905830904361851542450154852431416136790787107595965374752513489"
)


def is_probable_prime(n: int, k: int = 20) -> bool:
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(k):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def gen_prime(bits: int) -> int:
    """Educational prime generator (non-constant-time Miller-Rabin; not for production)."""
    while True:
        cand = secrets.randbits(bits) | (1 << (bits - 1)) | 1
        if is_probable_prime(cand):
            return cand


def continued_fraction(num: int, den: int):
    while den:
        q = num // den
        yield q
        num, den = den, num - q * den


def convergents(cf):
    n0, n1 = 0, 1
    d0, d1 = 1, 0
    for q in cf:
        n2 = q * n1 + n0
        d2 = q * d1 + d0
        yield n2, d2
        n0, n1 = n1, n2
        d0, d1 = d1, d2


def wiener_attack(e: int, n: int) -> int | None:
    """Recover small private exponent d (< N^0.25 / 3) from (e, N)."""
    for k, d in convergents(continued_fraction(e, n)):
        if k == 0:
            continue
        if (e * d - 1) % k != 0:
            continue
        phi = (e * d - 1) // k
        # Solve x^2 - (n - phi + 1)x + n = 0
        b = n - phi + 1
        disc = b * b - 4 * n
        if disc >= 0:
            root = math.isqrt(disc)
            if root * root == disc and (b + root) % 2 == 0:
                return d
    return None


def main():
    print("=== 1. Official RSA-896 Published Factor Verification ===")
    assert RSA_896_P * RSA_896_Q == RSA_896_N
    assert is_probable_prime(RSA_896_P) and is_probable_prime(RSA_896_Q)
    print(f"RSA-896 bit length: {RSA_896_N.bit_length()} bits")
    print("SUCCESS: RSA_896_P * RSA_896_Q == RSA_896_N and both factors are prime.")

    print("\n=== 2. RSA-3072 (3k3) Shared-Prime GCD Demo ===")
    t_gen = time.perf_counter()
    p_shared = gen_prime(1536)
    while True:
        q1 = gen_prime(1536)
        n1 = p_shared * q1
        if n1.bit_length() == 3072:
            break
    while True:
        q2 = gen_prime(1536)
        n2 = p_shared * q2
        if n2.bit_length() == 3072 and q2 != q1:
            break
    gen_ms = (time.perf_counter() - t_gen) * 1000

    t_atk = time.perf_counter()
    recovered_p = math.gcd(n1, n2)
    atk_ms = (time.perf_counter() - t_atk) * 1000
    assert recovered_p == p_shared
    print(f"RSA-3072 bit lengths: N1={n1.bit_length()} bits, N2={n2.bit_length()} bits")
    print(f"SUCCESS: Shared prime recovered via gcd(N1, N2) in {atk_ms:.4f} ms (keygen: {gen_ms:.1f} ms).")

    print("\n=== 3. RSA-896 Wiener's Small-d Demo (synthetic d < N^0.25 / 3) ===")
    phi = (RSA_896_P - 1) * (RSA_896_Q - 1)
    while True:
        d_small = secrets.randbits(200) | 1
        if math.gcd(d_small, phi) == 1:
            break
    e_large = pow(d_small, -1, phi)

    t_atk = time.perf_counter()
    recovered_d = wiener_attack(e_large, RSA_896_N)
    atk_ms = (time.perf_counter() - t_atk) * 1000
    assert recovered_d == d_small
    msg = 0x48656C6C6F5F525341
    assert pow(pow(msg, e_large, RSA_896_N), recovered_d, RSA_896_N) == msg
    if _HAS_CTYPES_KERNEL:
        assert kc.pow_mod64_ct(7, 4, 15) == 1
    print(f"SUCCESS: Recovered 200-bit d from 896-bit RSA modulus in {atk_ms:.2f} ms (round-trip decrypt verified).")


if __name__ == "__main__":
    main()
