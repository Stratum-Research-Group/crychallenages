"""Side-channel smoke tests (dudect-style) for the pure-Python PQC stack.

What this is: a fixed-vs-random Welch's t-test over wall-clock timings of
secret-dependent operations (ML-KEM decapsulation with valid vs implicitly
rejected ciphertexts; ML-DSA verification with valid vs corrupted signatures),
plus functional checks on the implicit-rejection path (no error, no early
abort, key output on failure).

What this is NOT: constant-time certification. Python timing is dominated by
interpreter and GC noise, and these pure-Python libraries make no constant-time
guarantee. A pass means no gross (microsecond-scale) timing difference was
measurable at this sample size, nothing more. Real constant-time assurance
needs a compiled implementation audited with tools such as dudect/ctgrind on
native code.

Sample size: SIDE_N env var (default 800 per class).
"""
import gc, os, random, time
import pytest
from kyber_py.ml_kem import ML_KEM_768
from dilithium_py.ml_dsa import ML_DSA_65

N = int(os.environ.get("SIDE_N", "800"))
T_BOUND = 10.0  # generous: catches only gross leaks (dudect uses 4.5 for native code)


def _welch_t(xs, ys):
    nx, ny = len(xs), len(ys)
    mx, my = sum(xs) / nx, sum(ys) / ny
    vx = sum((v - mx) ** 2 for v in xs) / (nx - 1)
    vy = sum((v - my) ** 2 for v in ys) / (ny - 1)
    return (mx - my) / ((vx / nx + vy / ny) ** 0.5), mx, my


def _measure(prep_a, prep_b, n):
    """Interleaved A/B timing in random order. Each prep returns a zero-arg
    thunk; only the thunk call is timed, so input setup is excluded."""
    times_a, times_b = [], []
    rng = random.Random(0xC0FFEE)
    order = [True] * n + [False] * n
    rng.shuffle(order)
    gc.disable()
    try:
        for is_a in order:
            thunk = (prep_a if is_a else prep_b)()
            t0 = time.perf_counter_ns()
            thunk()
            (times_a if is_a else times_b).append(time.perf_counter_ns() - t0)
    finally:
        gc.enable()
    return times_a, times_b


def _kem_pair():
    ek, dk = ML_KEM_768.keygen()
    K, c_good = ML_KEM_768.encaps(ek)
    c_bad = bytearray(c_good)
    c_bad[-1] ^= 1  # same length, fails re-encryption check -> implicit rejection
    return ek, dk, K, bytes(c_good), bytes(c_bad)


def test_mlkem_implicit_rejection_functional():
    """Decapsulation of an invalid ciphertext must not fail or abort: it
    returns a pseudorandom key (FIPS 203 implicit rejection, Algorithm 18)."""
    ek, dk, K, c_good, c_bad = _kem_pair()
    K_bad = ML_KEM_768.decaps(dk, c_bad)
    assert isinstance(K_bad, bytes) and len(K_bad) == 32
    assert K_bad != K
    assert ML_KEM_768.decaps(dk, c_good) == K


def test_mlkem_decaps_timing():
    ek, dk, K, c_good, c_bad = _kem_pair()

    def prep_valid():
        return lambda: ML_KEM_768.decaps(dk, c_good)

    def prep_invalid():
        return lambda: ML_KEM_768.decaps(dk, c_bad)

    ta, tb = _measure(prep_valid, prep_invalid, N)
    t, ma, mb = _welch_t(ta, tb)
    print(f"\nML-KEM-768 decaps: valid mean {ma/1e6:.3f} ms, invalid mean {mb/1e6:.3f} ms, "
          f"Welch t = {t:.2f} over N={N} per class")
    assert abs(t) < T_BOUND, f"gross timing difference: |t|={t:.1f}"


def _dsa_pair():
    pk, sk = ML_DSA_65.keygen()
    m = b"side channel probe message"
    sig = ML_DSA_65.sign(sk, m)
    bad = bytearray(sig)
    bad[5] ^= 1  # corrupt c_tilde: verification fails early in challenge hashing
    return pk, m, sig, bytes(bad)


def test_mldsa_verify_timing():
    pk, m, sig, bad = _dsa_pair()
    assert ML_DSA_65.verify(pk, m, sig) is True

    def prep_valid():
        return lambda: ML_DSA_65.verify(pk, m, sig)

    def prep_invalid():
        return lambda: ML_DSA_65.verify(pk, m, bad)

    ta, tb = _measure(prep_valid, prep_invalid, N)
    t, ma, mb = _welch_t(ta, tb)
    print(f"\nML-DSA-65 verify: valid mean {ma/1e6:.3f} ms, invalid mean {mb/1e6:.3f} ms, "
          f"Welch t = {t:.2f} over N={N} per class")
    assert abs(t) < T_BOUND, f"gross timing difference: |t|={t:.1f}"
