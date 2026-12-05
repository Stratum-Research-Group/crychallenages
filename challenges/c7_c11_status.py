#!/usr/bin/env python3
"""
C7 (Coppersmith partial-p) & C11 (ASCAD real traces) environment check.
Per spec: if required tool/dataset is absent, report 'not runnable here' without faking.
"""

import importlib.util

has_sage = importlib.util.find_spec("sage") is not None
print(f"C7 Coppersmith partial-p: {'AVAILABLE' if has_sage else 'not runnable here (SageMath not installed)'}")
print("C11 ASCAD Side-Channel: not run (ASCAD HDF5 dataset not downloaded)")
