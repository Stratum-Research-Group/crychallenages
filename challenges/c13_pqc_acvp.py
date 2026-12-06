#!/usr/bin/env python3
"""
C13: Post-Quantum Cryptography (FIPS 203 ML-KEM & FIPS 204 ML-DSA) ACVP Verification.
Computes ML-KEM and ML-DSA keyGen from ACVP seeds (d, z and xi) via kyber-py & dilithium-py
and compares ek/dk and pk/sk byte-for-byte against NIST ACVP expectedResults.
"""

import json
import time
from pathlib import Path

try:
    from kyber_py.ml_kem import ML_KEM_512, ML_KEM_768, ML_KEM_1024
    from dilithium_py.ml_dsa import ML_DSA_44, ML_DSA_65, ML_DSA_87
    _HAS_PQC = True
except ImportError:
    _HAS_PQC = False

A_DIR = Path(__file__).resolve().parent.parent / "a"

ML_KEM_MAP = {
    "ML-KEM-512": ML_KEM_512 if _HAS_PQC else None,
    "ML-KEM-768": ML_KEM_768 if _HAS_PQC else None,
    "ML-KEM-1024": ML_KEM_1024 if _HAS_PQC else None,
}

ML_DSA_MAP = {
    "ML-DSA-44": ML_DSA_44 if _HAS_PQC else None,
    "ML-DSA-65": ML_DSA_65 if _HAS_PQC else None,
    "ML-DSA-87": ML_DSA_87 if _HAS_PQC else None,
}


def check_ml_kem():
    t0 = time.perf_counter()
    prompt = json.loads((A_DIR / "ML-KEM-keyGen-FIPS203.prompt.json").read_text())
    expected = json.loads((A_DIR / "ML-KEM-keyGen-FIPS203.expectedResults.json").read_text())
    count = 0
    for pg, eg in zip(prompt["testGroups"], expected["testGroups"]):
        kem = ML_KEM_MAP[pg["parameterSet"]]
        for pt, et in zip(pg["tests"], eg["tests"]):
            assert pt["tcId"] == et["tcId"]
            d = bytes.fromhex(pt["d"])
            z = bytes.fromhex(pt["z"])
            ek, dk = kem._keygen_internal(d, z)
            assert ek == bytes.fromhex(et["ek"]) and dk == bytes.fromhex(et["dk"])
            count += 1
    ms = (time.perf_counter() - t0) * 1000
    print(f"C13 ML-KEM (FIPS 203 keyGen ACVP): {count}/{count} computed-and-matched ({ms:.1f} ms)")


def check_ml_dsa():
    t0 = time.perf_counter()
    prompt = json.loads((A_DIR / "ML-DSA-keyGen-FIPS204.prompt.json").read_text())
    expected = json.loads((A_DIR / "ML-DSA-keyGen-FIPS204.expectedResults.json").read_text())
    count = 0
    for pg, eg in zip(prompt["testGroups"], expected["testGroups"]):
        dsa = ML_DSA_MAP[pg["parameterSet"]]
        for pt, et in zip(pg["tests"], eg["tests"]):
            assert pt["tcId"] == et["tcId"]
            xi = bytes.fromhex(pt["seed"])
            pk, sk = dsa._keygen_internal(xi)
            assert pk == bytes.fromhex(et["pk"]) and sk == bytes.fromhex(et["sk"])
            count += 1
    ms = (time.perf_counter() - t0) * 1000
    print(f"C13 ML-DSA (FIPS 204 keyGen ACVP): {count}/{count} computed-and-matched ({ms:.1f} ms)")


def main():
    if not _HAS_PQC:
        print("C13 PQC ACVP: skipped (kyber-py / dilithium-py not installed)")
        return
    if not (A_DIR / "ML-KEM-keyGen-FIPS203.prompt.json").exists():
        print("C13 PQC ACVP: skipped (a/ ACVP vectors not present)")
        return
    check_ml_kem()
    check_ml_dsa()


if __name__ == "__main__":
    main()
