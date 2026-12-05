#!/usr/bin/env python3
"""
C3: Shared-Prime Key Corpus (Batch GCD via Product Tree & Remainder Tree).
Reference: Heninger et al., "Mining your Ps and Qs", USENIX Security 2012.
"""

import math
import random
import time


def product_tree(X: list[int]) -> list[list[int]]:
    tree = [X]
    while len(tree[-1]) > 1:
        cur = tree[-1]
        nxt = [cur[i] * cur[i + 1] for i in range(0, len(cur) - 1, 2)]
        if len(cur) % 2 == 1:
            nxt.append(cur[-1])
        tree.append(nxt)
    return tree


def batch_gcd(X: list[int]) -> list[int]:
    if len(X) <= 1:
        return [1] * len(X)
    tree = product_tree(X)
    R = tree[-1]
    for level in reversed(tree[:-1]):
        R = [R[i // 2] % (level[i] * level[i]) for i in range(len(level))]
    return [math.gcd(r // n, n) for r, n in zip(R, X)]


def run_corpus(N_keys: int = 1000, K_planted: int = 20, bits: int = 512, seed: int = 42):
    rng = random.Random(seed)
    t_gen = time.perf_counter()
    # Use fast odd random moduli for corpus-scale batch-GCD timing + planted shared prime
    p_shared = (rng.getrandbits(bits // 2) | (1 << (bits // 2 - 1)) | 1)
    moduli = []
    planted_idx = set(rng.sample(range(N_keys), K_planted))
    for i in range(N_keys):
        if i in planted_idx:
            q = (rng.getrandbits(bits // 2) | (1 << (bits // 2 - 1)) | 1)
            moduli.append(p_shared * q)
        else:
            moduli.append((rng.getrandbits(bits) | (1 << (bits - 1)) | 1))
    gen_ms = (time.perf_counter() - t_gen) * 1000

    t_gcd = time.perf_counter()
    gcds = batch_gcd(moduli)
    gcd_ms = (time.perf_counter() - t_gcd) * 1000
    found = {i for i, g in enumerate(gcds) if g > 1}
    assert planted_idx.issubset(found), f"Missed planted keys: {planted_idx - found}"
    print(f"C3 Batch GCD (N={N_keys}, K={K_planted}, {bits}-bit): found={len(planted_idx)}/{K_planted} planted (gcd={gcd_ms:.1f} ms, gen={gen_ms:.1f} ms)")


def main():
    run_corpus(N_keys=1000, K_planted=20, bits=512, seed=42)
    run_corpus(N_keys=10000, K_planted=20, bits=512, seed=43)


if __name__ == "__main__":
    main()
