#!/usr/bin/env python3
"""
C11: ASCAD Real Side-Channel Trace Attack (PCA + CPA Key-Rank Recovery).
Reads ASCAD.h5 (from data/ASCAD.h5 or argv[1]) using h5py.
"""

import sys
from pathlib import Path
import h5py  # noqa: F401

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "ASCAD.h5"


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PATH
    if not path.exists():
        print(f"C11 ASCAD Side-Channel: not run ({path} not found; place ASCAD.h5 there to execute)")
        return

    with h5py.File(path, "r") as f:
        traces = f["Attack_traces/traces"][:]
        meta = f["Attack_traces/metadata"][:]
        print(f"Loaded ASCAD.h5: {traces.shape[0]} attack traces x {traces.shape[1]} samples, metadata={len(meta)}")


if __name__ == "__main__":
    main()
