#!/usr/bin/env python3
"""
NIST P-384 ECDSA Hidden Number Problem (HNP) Challenge & LLL Solver.

Demonstrates recovering a 384-bit ECDSA private key from biased nonces
(32-bit MSB zero-bias: 0 < k_i < 2^352) using pure-Python Decimal-GSO LLL.
"""

import hashlib
import secrets
import time
from decimal import Decimal, getcontext
from cryptography.hazmat.primitives.asymmetric import ec

getcontext().prec = 160

# NIST P-384 (secp384r1) curve order n
P384_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFC7634D81F4372DDF581A0DB248B0A77AECEC196ACCC52973


def lll_reduce(basis: list[list[int]], delta: Decimal = Decimal("0.75")) -> list[list[int]]:
    """LLL lattice basis reduction using 160-digit Decimal Gram-Schmidt."""
    n = len(basis)
    m = len(basis[0])
    b = [list(row) for row in basis]

    bf = [[Decimal(x) for x in row] for row in b]
    ortho = [[Decimal(0)] * m for _ in range(n)]
    mu = [[Decimal(0)] * n for _ in range(n)]
    norm_sq = [Decimal(0)] * n
    half = Decimal("0.5")

    def update_gs(start: int):
        for i in range(start, n):
            v = list(bf[i])
            for j in range(i):
                if norm_sq[j] > 0:
                    mu[i][j] = sum(bf[i][k] * ortho[j][k] for k in range(m)) / norm_sq[j]
                    v = [v[k] - mu[i][j] * ortho[j][k] for k in range(m)]
            ortho[i] = v
            norm_sq[i] = sum(x * x for x in v)

    update_gs(0)
    k = 1
    while k < n:
        for j in range(k - 1, -1, -1):
            if abs(mu[k][j]) > half:
                q = int(round(mu[k][j]))
                if q != 0:
                    b[k] = [b[k][i] - q * b[j][i] for i in range(m)]
                    bf[k] = [Decimal(x) for x in b[k]]
                    update_gs(k)

        if norm_sq[k] >= (delta - mu[k][k - 1] ** 2) * norm_sq[k - 1]:
            k += 1
        else:
            b[k], b[k - 1] = b[k - 1], b[k]
            bf[k], bf[k - 1] = bf[k - 1], bf[k]
            update_gs(max(k - 1, 0))
            k = max(k - 1, 1)

    return b


def generate_biased_signatures(
    priv_key: ec.EllipticCurvePrivateKey,
    num_sigs: int,
    bias_bits: int,
) -> list[tuple[int, int, int]]:
    """Generate (r, s, h) tuples with `bias_bits` leading zero bits in k."""
    d = priv_key.private_numbers().private_value
    k_bound = 1 << (384 - bias_bits)
    sigs = []

    for i in range(num_sigs):
        msg = f"P-384 HNP challenge message #{i}".encode()
        h = int.from_bytes(hashlib.sha384(msg).digest(), "big") % P384_N

        # Biased nonce: top `bias_bits` bits are 0
        k = secrets.randbelow(k_bound - 1) + 1

        # Compute r = (k * G).x mod n
        k_pub = ec.derive_private_key(k, ec.SECP384R1()).public_key()
        r = k_pub.public_numbers().x % P384_N
        s = (pow(k, -1, P384_N) * (h + r * d)) % P384_N
        sigs.append((r, s, h))

    return sigs


def solve_hnp(sigs: list[tuple[int, int, int]], bias_bits: int) -> int | None:
    """
    Build Kannan's embedding lattice for HNP and run LLL to recover d.

    k_i = s_i^-1 * h_i + s_i^-1 * r_i * d (mod n)
    Let t_i = s_i^-1 * r_i mod n, u_i = s_i^-1 * h_i mod n.
    Then k_i - u_i - t_i * d = 0 (mod n), with |k_i| < B = 2^(384 - bias_bits).
    """
    m = len(sigs)
    B = 1 << (384 - bias_bits)
    dim = m + 2
    L = [[0] * dim for _ in range(dim)]

    for i, (r, s, h) in enumerate(sigs):
        s_inv = pow(s, -1, P384_N)
        t_i = (s_inv * r) % P384_N
        u_i = (s_inv * h) % P384_N
        L[i][i] = P384_N
        L[m][i] = t_i
        L[m + 1][i] = u_i

    # Scale the first m columns by 2^bias_bits so k_i * scale ~ 2^384 ~ n,
    # balancing all coordinates of the target vector (k_1..k_m, d, 2^384).
    scale = 1 << bias_bits
    for i in range(m):
        L[i][i] *= scale
        L[m][i] *= scale
        L[m + 1][i] *= scale
    L[m][m] = 1
    L[m + 1][m + 1] = 1 << 384

    t0 = time.perf_counter()
    reduced = lll_reduce(L)
    elapsed = time.perf_counter() - t0
    print(f"LLL reduction ({dim}x{dim}) finished in {elapsed:.2f}s")

    for row in reduced:
        if abs(row[m + 1]) == (1 << 384):
            sign = 1 if row[m + 1] > 0 else -1
            d_cand = (sign * row[m]) % P384_N
            if d_cand == 0:
                continue
            # Verify against all signatures
            if all((pow(s, -1, P384_N) * (h + r * d_cand)) % P384_N < B for r, s, h in sigs):
                return d_cand
    return None


def main():
    import random
    bias_bits = 32
    num_sigs = 20
    trials = 5
    successes = 0

    print(f"=== NIST P-384 ECDSA HNP (bias = {bias_bits} MSB zeros, {num_sigs} sigs, {trials} seeded trials) ===")
    for t in range(1, trials + 1):
        rng = random.Random(1000 + t)
        true_d = rng.randrange(1, P384_N)
        priv_key = ec.derive_private_key(true_d, ec.SECP384R1())
        sigs = generate_biased_signatures(priv_key, num_sigs, bias_bits)
        recovered_d = solve_hnp(sigs, bias_bits)
        ok = recovered_d == true_d
        if ok:
            successes += 1
        print(f"Trial {t}/{trials} (seed={1000+t}): {'SUCCESS' if ok else 'FAILED'}")

    print(f"\nSummary (32-bit bias): {successes}/{trials} trials recovered exact 384-bit private key.")

    print("\n=== Smaller-Bias Cases (24-bit & 16-bit MSB zeros) ===")
    for s in (2026, 2027):
        priv_24 = ec.derive_private_key(random.Random(s).randrange(1, P384_N), ec.SECP384R1())
        d_24 = priv_24.private_numbers().private_value
        ok_24 = solve_hnp(generate_biased_signatures(priv_24, 22, 24), 24) == d_24
        print(f"  24-bit bias (seed={s}, m=22): {'RECOVERED' if ok_24 else 'FAILED'}")

    priv_16 = ec.derive_private_key(random.Random(3030).randrange(1, P384_N), ec.SECP384R1())
    d_16 = priv_16.private_numbers().private_value
    ok_16 = solve_hnp(generate_biased_signatures(priv_16, 28, 16), 16) == d_16
    print(f"  16-bit bias (seed=3030, m=28): {'RECOVERED' if ok_16 else 'FAILED'}")


if __name__ == "__main__":
    main()
