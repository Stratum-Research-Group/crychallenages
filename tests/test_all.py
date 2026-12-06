import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import exponential_bypass_methods as ebm
import kernels_ctypes as kc
import pca_analysis as pca
import rsa896_3k3_challenges as rsa_ch


def test_rsa896_factors():
    assert rsa_ch.RSA_896_P * rsa_ch.RSA_896_Q == rsa_ch.RSA_896_N


def test_wiener_attack():
    p, q = 1000000007, 1000000009
    n, phi = p * q, (p - 1) * (q - 1)
    d = 17
    e = pow(d, -1, phi)
    assert rsa_ch.wiener_attack(e, n) == d


def test_shor_and_sieve():
    assert ebm.qft_period_find(7, 15) == 4
    p, q = ebm.smooth_relation_factor(131071 * 131101, bound=250)
    assert p * q == 131071 * 131101


def test_ctypes_kernels():
    assert kc.pow_mod64_ct(7, 4, 15) == 1
    assert kc.tonelli_shanks(10, 13) in (6, 7)


def test_pca():
    proj, exp = pca.pca_fit_transform([[1.0, 2.0], [2.0, 4.0], [3.0, 6.0]], n_components=1)
    assert len(proj) == 3 and exp[0] > 0.99


def test_residual_demos():
    import residual_attacks_and_solutions as ras
    ras.demo_bellcore_crt_fault()
    ras.demo_oaep_vs_pkcs1v15()
    ras.demo_ecdsa_malleability()


def test_p384_hnp_32bit():
    import random
    import p384_hnp_challenge as hnp
    from cryptography.hazmat.primitives.asymmetric import ec
    for s in (1001, 1002):
        d = random.Random(s).randrange(1, hnp.P384_N)
        priv = ec.derive_private_key(d, ec.SECP384R1())
        sigs = hnp.generate_biased_signatures(priv, 20, 32)
        assert hnp.solve_hnp(sigs, 32) == d


def test_p384_hnp_24bit():
    import random
    import p384_hnp_challenge as hnp
    from cryptography.hazmat.primitives.asymmetric import ec
    d = random.Random(2026).randrange(1, hnp.P384_N)
    priv = ec.derive_private_key(d, ec.SECP384R1())
    sigs = hnp.generate_biased_signatures(priv, 22, 24)
    assert hnp.solve_hnp(sigs, 24) == d


def test_proper_challenges_smoke():
    import challenges.c1_c2a_verify as c1
    import challenges.c2b_factoring_ladder as c2b
    assert c1.verify_rsa("C1", c1.RSA_896_N, c1.RSA_896_P, c1.RSA_896_Q, 896)["status"] == "PASS"
    assert c2b.pollard_rho_brent(131071 * 131101, seed=42) in (131071, 131101)


def test_pqc_acvp():
    import challenges.c13_pqc_acvp as c13
    if not (c13.A_DIR / "ML-KEM-keyGen-FIPS203.prompt.json").exists():
        try:
            import pytest
            pytest.skip("a/ ACVP vectors not present")
        except ImportError:
            print("SKIP: test_pqc_acvp (a/ ACVP vectors not present)")
            return
    c13.check_ml_kem()
    c13.check_ml_dsa()


def test_c11_ascad_smoke():
    import challenges.c11_ascad_pca as c11
    res = c11.main()
    assert res is not None, "data/ASCAD.h5 missing"
    med_real, med_ctrl = res
    assert med_real > 80 and med_ctrl > 80


def test_c14_to_c23_smoke():
    import challenges.c14_common_modulus as c14
    import challenges.c15_pohlig_hellman as c15
    import challenges.c16_invalid_curve_ecdh as c16
    import challenges.c17_aes_gcm_nonce_reuse as c17
    import challenges.c18_cbc_padding_oracle as c18
    import challenges.c19_fermat_close_primes as c19
    import challenges.c20_franklin_reiter as c20
    import challenges.c21_mt19937_clone as c21
    import challenges.c22_hash_length_extension as c22
    import challenges.c23_e3_sig_forgery as c23
    import challenges.c25_sha1_space_probes as c25
    c14.main()
    c15.main()
    c16.main()
    c17.main()
    c18.main()
    c19.main()
    c20.main()
    c21.main()
    c22.main()
    c23.main()
    c25.main()


def test_c24_to_c28_smoke():
    import challenges.c24_lwe_bkz_ladder as c24
    import challenges.c27_kocher_timing as c27
    import challenges.c28_ecdsa_lcg_nonces as c28
    c24.main()
    c27.main()
    c28.main()
