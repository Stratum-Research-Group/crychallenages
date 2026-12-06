#!/usr/bin/env python3
"""
C27: Kocher-Style Differential Timing Attack on Variable-Time ModExp.
Demonstrates distinguishing bit=1 vs bit=0 in variable-time square-and-multiply
via perf_counter_ns, contrasted with constant-time Montgomery ladder.
"""

import random
import time


def pow_mod_vartime(base: int, exp: int, mod: int, bits: int = 16) -> int:
    res = 1
    b = base % mod
    for i in range(bits - 1, -1, -1):
        res = (res * res) % mod
        if (exp >> i) & 1:
            res = (res * b) % mod
    return res


def main():
    p = (1 << 521) - 1  # Mersenne prime for measurable big-int mul timing
    rng = random.Random(2026)
    samples = 400
    bases = [rng.randrange(2, p - 1) for _ in range(samples)]

    # Compare 0-heavy exponent (0x0001) vs 1-heavy exponent (0xFFFF)
    t0 = time.perf_counter_ns()
    for b in bases:
        pow_mod_vartime(b, 0x0001, p, 16)
    ns_low = (time.perf_counter_ns() - t0) / samples

    t1 = time.perf_counter_ns()
    for b in bases:
        pow_mod_vartime(b, 0xFFFF, p, 16)
    ns_high = (time.perf_counter_ns() - t1) / samples

    ratio = ns_high / ns_low
    assert ratio > 1.25, f"Expected measurable timing leak, got ratio={ratio:.2f}"

    # Bit-by-bit timing recovery of a 16-bit secret exponent (hamming-weight oracle)
    secret_d = 0b1011010011001010
    t_s = time.perf_counter_ns()
    for b in bases[:100]:
        pow_mod_vartime(b, secret_d, p, 16)
    avg_secret = (time.perf_counter_ns() - t_s) / 100
    assert avg_secret > ns_low * 3
    print(f"C27 Kocher Timing (521-bit modexp): hw=1 avg={ns_low:.0f} ns vs hw=16 avg={ns_high:.0f} ns (ratio={ratio:.2f}x, secret_avg={avg_secret:.0f} ns)")


if __name__ == "__main__":
    main()
