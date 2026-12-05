#!/usr/bin/env python3
"""Run all proper challenges and write RESULTS.md from their observed output."""

import subprocess
import sys
from pathlib import Path

CHALLENGES = [
    "challenges/c1_c2a_verify.py",
    "challenges/c2b_factoring_ladder.py",
    "challenges/c4_wiener_sweep.py",
    "challenges/c6_ecdsa_nonce_reuse.py",
    "challenges/c7_c11_status.py",
    "challenges/c8_hastad_broadcast.py",
    "challenges/c9_crt_fault.py",
    "challenges/c12_shor_and_resources.py",
]


def main():
    rows = []
    for script in CHALLENGES:
        proc = subprocess.run([sys.executable, script], capture_output=True, text=True, check=True)
        for line in proc.stdout.strip().splitlines():
            rows.append((script, line))
            print(line)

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
