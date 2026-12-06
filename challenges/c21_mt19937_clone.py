#!/usr/bin/env python3
"""
C21: MT19937 State Cloning (Weak Randomness, 100/100 future outputs predicted).
Untempers 624 consecutive 32-bit outputs from Python's random.Random to clone state.
"""

import random
import time


def untemper(y: int) -> int:
    # Reverse: y ^= (y >> 18)
    y ^= y >> 18
    # Reverse: y ^= (y << 15) & 0xefc60000
    y ^= (y << 15) & 0xEFC60000
    # Reverse: y ^= (y << 7) & 0x9d2c5680
    tmp = y
    for _ in range(4):
        tmp = y ^ ((tmp << 7) & 0x9D2C5680)
    y = tmp
    # Reverse: y ^= (y >> 11)
    tmp = y
    for _ in range(2):
        tmp = y ^ (tmp >> 11)
    return tmp & 0xFFFFFFFF


def main():
    t0 = time.perf_counter()
    victim = random.Random(2026)
    observed = [victim.getrandbits(32) for _ in range(624)]
    cloned_state = tuple(untemper(x) for x in observed)

    clone = random.Random()
    clone.setstate((3, cloned_state + (624,), None))

    trials = 100
    ok = sum(1 for _ in range(trials) if clone.getrandbits(32) == victim.getrandbits(32))
    # Negative control: secrets.randbits(32) (OS CSPRNG)
    import secrets
    ctrl_ok = sum(1 for _ in range(trials) if clone.getrandbits(32) == secrets.randbits(32))
    ms = (time.perf_counter() - t0) * 1000
    assert ok == trials and ctrl_ok == 0
    print(f"C21 MT19937 State Clone: {ok}/{trials} future 32-bit outputs predicted, csprng_ctrl={ctrl_ok}/{trials} ({ms:.2f} ms)")


if __name__ == "__main__":
    main()
