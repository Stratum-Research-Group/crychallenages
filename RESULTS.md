# Proper Challenges Results

Generated automatically by `challenges/run_all.py`.

| Script | Observed Output |
| :--- | :--- |
| `challenges/c1_c2a_verify.py` | `C1: RSA-896 (896 bits): PASS (30.28 ms)` |
| `challenges/c1_c2a_verify.py` | `C2A: RSA-250 (829 bits): PASS (17.8 ms)` |
| `challenges/c2b_factoring_ladder.py` | `C2B 35-bit (11 digits): 17183539171 -> 131101 x 131071 (0.15 ms)` |
| `challenges/c2b_factoring_ladder.py` | `C2B 48-bit (15 digits): 281475647799167 -> 16777259 x 16777213 (0.32 ms)` |
| `challenges/c2b_factoring_ladder.py` | `C2B 60-bit (19 digits): 1152921470247108503 -> 1073741827 x 1073741789 (3.83 ms)` |
| `challenges/c4_wiener_sweep.py` | `C4 Wiener (1024-bit, delta=0.20): 20/20 recovered (8.3 ms)` |
| `challenges/c4_wiener_sweep.py` | `C4 Wiener (1024-bit, delta=0.25): 16/20 recovered (19.4 ms)` |
| `challenges/c4_wiener_sweep.py` | `C4 Wiener (1024-bit, delta=0.28): 0/20 recovered (20.7 ms)` |
| `challenges/c4_wiener_sweep.py` | `C4 Wiener (1024-bit, delta=0.30): 0/20 recovered (20.5 ms)` |
| `challenges/c4_wiener_sweep.py` | `C4 Wiener (1024-bit, delta=0.33): 0/20 recovered (44.4 ms)` |
| `challenges/c4_wiener_sweep.py` | `C4 Wiener (1024-bit, delta=0.40): 0/20 recovered (23.7 ms)` |
| `challenges/c6_ecdsa_nonce_reuse.py` | `C6 P-256: recovered=1000/1000, neg_ctrl=0/1000 (252.0 ms)` |
| `challenges/c6_ecdsa_nonce_reuse.py` | `C6 P-384: recovered=1000/1000, neg_ctrl=0/1000 (1953.1 ms)` |
| `challenges/c7_c11_status.py` | `C7 Coppersmith partial-p: not runnable here (SageMath not installed)` |
| `challenges/c7_c11_status.py` | `C11 ASCAD Side-Channel: not run (ASCAD HDF5 dataset not downloaded)` |
| `challenges/c8_hastad_broadcast.py` | `C8 Hastad (e=3, 2048-bit): unpadded=200/200, oaep_ctrl=0/200 (3739.3 ms)` |
| `challenges/c9_crt_fault.py` | `C9 Bellcore CRT Fault (2048-bit): recovered=1000/1000, guarded_ctrl=0/1000 (5754.1 ms)` |
| `challenges/c12_shor_and_resources.py` | `C12 Shor Sim (N=15, a=7): 7/20 runs factored (109.0 ms)` |
| `challenges/c12_shor_and_resources.py` | `C12 Shor Sim (N=21, a=2): 6/20 runs factored (57.6 ms)` |
| `challenges/c12_shor_and_resources.py` | `C12 Shor Sim (N=35, a=2): 7/20 runs factored (40.9 ms)` |
| `challenges/c12_shor_and_resources.py` | `RSA-2048 Resource Estimate (Gidney & Ekerå, Quantum 5, 433, 2021): ~20M noisy qubits, ~8 hours.` |
