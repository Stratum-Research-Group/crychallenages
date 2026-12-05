#!/usr/bin/env python3
"""Run all proper challenges and write RESULTS.md from their observed output."""

import shutil
import subprocess
import sys
from pathlib import Path

CHALLENGES = [
    ("python3", "challenges/c1_c2a_verify.py"),
    ("python3", "challenges/c2b_factoring_ladder.py"),
    ("python3", "challenges/c4_wiener_sweep.py"),
    ("python3", "challenges/c5_hnp_fpylll_grid.py"),
    ("python3", "challenges/c6_ecdsa_nonce_reuse.py"),
    ("sage", "challenges/c7_coppersmith.sage"),
    ("python3", "challenges/c8_hastad_broadcast.py"),
    ("python3", "challenges/c9_crt_fault.py"),
    ("python3", "challenges/c12_shor_and_resources.py"),
    ("python3", "challenges/c13_pqc_acvp.py"),
]


def main():
    rows = []
    for runner, script in CHALLENGES:
        if runner == "sage" and shutil.which("sage") is None:
            line = f"[SKIP] {script}: sage not installed"
            rows.append((script, line))
            print(line)
            continue
        try:
            proc = subprocess.run([runner, script], capture_output=True, text=True, check=True)
            for line in proc.stdout.strip().splitlines():
                status = "SKIP" if "skipped" in line.lower() else "PASS"
                rows.append((script, f"[{status}] {line}"))
                print(line)
        except subprocess.CalledProcessError as exc:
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


if __name__ == "__main__":
    main()
