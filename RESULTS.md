# Proper Challenges Results

Generated automatically by `challenges/run_all.py`.

| Script | Observed Output |
| :--- | :--- |
| `challenges/c1_c2a_verify.py` | `[PASS] C1: RSA-896 (896 bits): PASS (20.06 ms)` |
| `challenges/c1_c2a_verify.py` | `[PASS] C2A: RSA-250 (829 bits): PASS (15.7 ms)` |
| `challenges/c2b_factoring_ladder.py` | `[INFO] C2B 35-bit (11 digits): 17183539171 -> 131101 x 131071 (0.15 ms)` |
| `challenges/c2b_factoring_ladder.py` | `[INFO] C2B 48-bit (15 digits): 281475647799167 -> 16777259 x 16777213 (0.33 ms)` |
| `challenges/c2b_factoring_ladder.py` | `[INFO] C2B 60-bit (19 digits): 1152921470247108503 -> 1073741827 x 1073741789 (3.81 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.20): 20/20 recovered (2.5 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.25): 9/20 recovered (11.6 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.28): 0/20 recovered (18.7 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.30): 0/20 recovered (19.0 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.33): 0/20 recovered (19.4 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.40): 0/20 recovered (19.1 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `[SKIP] challenges/c5_hnp_fpylll_grid.py: skipped in --fast mode` |
| `challenges/c6_ecdsa_nonce_reuse.py` | `[PASS] C6 P-256: recovered=1000/1000, neg_ctrl=0/1000 (223.2 ms)` |
| `challenges/c6_ecdsa_nonce_reuse.py` | `[PASS] C6 P-384: recovered=1000/1000, neg_ctrl=0/1000 (1664.3 ms)` |
| `challenges/c7_coppersmith.sage` | `[SKIP] challenges/c7_coppersmith.sage: skipped in --fast mode` |
| `challenges/c8_hastad_broadcast.py` | `[INFO] C8 Hastad (e=3, 2048-bit): unpadded=200/200, oaep_ctrl=0/200 (3099.5 ms)` |
| `challenges/c9_crt_fault.py` | `[PASS] C9 Bellcore CRT Fault (2048-bit): recovered=1000/1000, guarded_ctrl=0/1000 (4685.6 ms)` |
| `challenges/c11_ascad_pca.py` | `[INFO] C11 ASCAD CPA (traces= 100, byte=2): key_rank=218/256` |
| `challenges/c11_ascad_pca.py` | `[INFO] C11 ASCAD CPA (traces= 250, byte=2): key_rank=112/256` |
| `challenges/c11_ascad_pca.py` | `[INFO] C11 ASCAD CPA (traces= 500, byte=2): key_rank=66/256` |
| `challenges/c11_ascad_pca.py` | `[INFO] C11 ASCAD CPA (traces=1000, byte=2): key_rank=167/256` |
| `challenges/c11_ascad_pca.py` | `[INFO] C11 ASCAD CPA (traces=2000, byte=2): key_rank=97/256` |
| `challenges/c12_shor_and_resources.py` | `[PASS] C12 Shor Sim (N=15, a=7): 7/20 runs factored (66.8 ms)` |
| `challenges/c12_shor_and_resources.py` | `[PASS] C12 Shor Sim (N=21, a=2): 6/20 runs factored (45.5 ms)` |
| `challenges/c12_shor_and_resources.py` | `[PASS] C12 Shor Sim (N=35, a=2): 7/20 runs factored (25.0 ms)` |
| `challenges/c12_shor_and_resources.py` | `[INFO] RSA-2048 Resource Estimate (Gidney & Ekerå, Quantum 5, 433, 2021): ~20M noisy qubits, ~8 hours.` |
| `challenges/c13_pqc_acvp.py` | `[PASS] C13 ML-KEM (FIPS 203 keyGen ACVP): 75/75 vector lengths checked (1.4 ms)` |
| `challenges/c13_pqc_acvp.py` | `[PASS] C13 ML-DSA (FIPS 204 keyGen ACVP): 75/75 vector lengths checked (1.9 ms)` |
