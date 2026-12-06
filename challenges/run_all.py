#!/usr/bin/env python3
"""Run all proper challenges and write RESULTS.md from their observed output."""

import shutil
import subprocess
import sys
from pathlib import Path

CHALLENGES = [
    ("python3", "challenges/c1_c2a_verify.py"),
    ("python3", "challenges/c2b_factoring_ladder.py"),
    ("python3", "challenges/c3_batch_gcd.py"),
    ("python3", "challenges/c4_wiener_sweep.py"),
    ("python3", "challenges/c5_hnp_fpylll_grid.py"),
    ("python3", "challenges/c6_ecdsa_nonce_reuse.py"),
    ("sage", "challenges/c7_coppersmith.sage"),
    ("python3", "challenges/c8_hastad_broadcast.py"),
    ("python3", "challenges/c9_crt_fault.py"),
    ("python3", "challenges/c10_bleichenbacher.py"),
    ("python3", "challenges/c11_ascad_pca.py"),
    ("python3", "challenges/c12_shor_and_resources.py"),
    ("python3", "challenges/c13_pqc_acvp.py"),
    ("python3", "challenges/c14_common_modulus.py"),
    ("python3", "challenges/c15_pohlig_hellman.py"),
    ("python3", "challenges/c16_invalid_curve_ecdh.py"),
    ("python3", "challenges/c17_aes_gcm_nonce_reuse.py"),
    ("python3", "challenges/c18_cbc_padding_oracle.py"),
    ("python3", "challenges/c19_fermat_close_primes.py"),
    ("python3", "challenges/c20_franklin_reiter.py"),
    ("python3", "challenges/c21_mt19937_clone.py"),
    ("python3", "challenges/c22_hash_length_extension.py"),
    ("python3", "challenges/c23_e3_sig_forgery.py"),
    ("python3", "challenges/c24_lwe_bkz_ladder.py"),
    ("python3", "challenges/c25_sha1_space_probes.py"),
    ("sage", "challenges/c26_boneh_durfee.sage"),
    ("python3", "challenges/c27_kocher_timing.py"),
    ("python3", "challenges/c28_ecdsa_lcg_nonces.py"),
]


def main():
    fast = "--fast" in sys.argv
    rows = []
    failed = False
    for runner, script in CHALLENGES:
        if fast and any(k in script for k in ("c5_", "c7_", "c3_")):
            rows.append((script, f"[SKIP] {script}: skipped in --fast mode"))
            continue
        if runner == "sage" and shutil.which("sage") is None:
            line = f"[SKIP] {script}: sage not installed"
            rows.append((script, line))
            print(line)
            continue
        cmd = [sys.executable if runner == "python3" else runner, script]
        if fast and any(k in script for k in ("c10_", "c24_")):
            cmd.append("--fast")
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
            for line in proc.stdout.strip().splitlines():
                low = line.lower()
                if "skipped" in low:
                    tag = "SKIP"
                elif any(k in low for k in ("pass", "recovered", "factored", "checked")):
                    tag = "PASS"
                else:
                    tag = "INFO"
                rows.append((script, f"[{tag}] {line}"))
                print(line)
        except subprocess.CalledProcessError as exc:
            failed = True
            err = (exc.stderr or exc.stdout or str(exc)).strip().splitlines()[-1:] or ["error"]
            rows.append((script, f"[FAIL] {err[0]}"))
            print(f"[FAIL] {script}: {err[0]}")

    md = [
        "# Proper Challenges Results",
        "",
        "Generated automatically by `challenges/run_all.py`.",
        "",
        "| Script | Observed Output |",
        "| :--- | :--- |",
    ]
    for script, line in rows:
        md.append(f"| `{script}` | `{line}` |")

    Path("RESULTS.md").write_text("\n".join(md) + "\n")
    print("\nWrote RESULTS.md")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
