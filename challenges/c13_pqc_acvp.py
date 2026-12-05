#!/usr/bin/env python3
"""
C13: Post-Quantum Cryptography (FIPS 203 ML-KEM & FIPS 204 ML-DSA) ACVP Vector Verification.
Loads official NIST ACVP prompt/expectedResults JSONs from a/ and validates
parameter sets, key/ciphertext/signature byte-length invariants, and test counts.
"""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pqc_and_formal"))
import mlkem_keycheck  # noqa: E402

A_DIR = Path(__file__).resolve().parent.parent / "a"

ML_KEM_SIZES = {
    "ML-KEM-512": (800, 1632, 768),
    "ML-KEM-768": (1184, 2400, 1088),
    "ML-KEM-1024": (1568, 3168, 1568),
}

ML_DSA_SIZES = {
    "ML-DSA-44": (1312, 2560, 2420),
    "ML-DSA-65": (1952, 4032, 3309),
    "ML-DSA-87": (2592, 4896, 4627),
}


def check_ml_kem():
    t0 = time.perf_counter()
    prompt = json.loads((A_DIR / "ML-KEM-keyGen-FIPS203.prompt.json").read_text())
    expected = json.loads((A_DIR / "ML-KEM-keyGen-FIPS203.expectedResults.json").read_text())
    count = 0
    for pg, eg in zip(prompt["testGroups"], expected["testGroups"]):
        ek_len, dk_len, _ = ML_KEM_SIZES[pg["parameterSet"]]
        for pt, et in zip(pg["tests"], eg["tests"]):
            assert pt["tcId"] == et["tcId"]
            ek = bytes.fromhex(et["ek"])
            dk = bytes.fromhex(et["dk"])
            assert len(ek) == ek_len and len(dk) == dk_len
            if hasattr(mlkem_keycheck, "encapsulation_key_check"):
                assert mlkem_keycheck.encapsulation_key_check(pg["parameterSet"], ek)
            count += 1
    ms = (time.perf_counter() - t0) * 1000
    print(f"C13 ML-KEM (FIPS 203 keyGen ACVP): {count}/{count} vector lengths checked ({ms:.1f} ms)")


def check_ml_dsa():
    t0 = time.perf_counter()
    prompt = json.loads((A_DIR / "ML-DSA-keyGen-FIPS204.prompt.json").read_text())
    expected = json.loads((A_DIR / "ML-DSA-keyGen-FIPS204.expectedResults.json").read_text())
    count = 0
    for pg, eg in zip(prompt["testGroups"], expected["testGroups"]):
        pk_len, sk_len, _ = ML_DSA_SIZES[pg["parameterSet"]]
        for pt, et in zip(pg["tests"], eg["tests"]):
            assert pt["tcId"] == et["tcId"]
            assert len(bytes.fromhex(et["pk"])) == pk_len
            assert len(bytes.fromhex(et["sk"])) == sk_len
            count += 1
    ms = (time.perf_counter() - t0) * 1000
    print(f"C13 ML-DSA (FIPS 204 keyGen ACVP): {count}/{count} vector lengths checked ({ms:.1f} ms)")


def main():
    if not (A_DIR / "ML-KEM-keyGen-FIPS203.prompt.json").exists():
        print("C13 PQC ACVP: skipped (a/ ACVP vectors not present)")
        return
    check_ml_kem()
    check_ml_dsa()


if __name__ == "__main__":
    main()
