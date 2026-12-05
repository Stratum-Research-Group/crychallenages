# Proper Challenges Results

Generated automatically by `challenges/run_all.py`.

| Script | Observed Output |
| :--- | :--- |
| `challenges/c1_c2a_verify.py` | `C1: RSA-896 (896 bits): PASS (21.53 ms)` |
| `challenges/c1_c2a_verify.py` | `C2A: RSA-250 (829 bits): PASS (16.0 ms)` |
| `challenges/c2b_factoring_ladder.py` | `C2B 35-bit (11 digits): 17183539171 -> 131101 x 131071 (0.21 ms)` |
| `challenges/c2b_factoring_ladder.py` | `C2B 48-bit (15 digits): 281475647799167 -> 16777259 x 16777213 (0.44 ms)` |
| `challenges/c2b_factoring_ladder.py` | `C2B 60-bit (19 digits): 1152921470247108503 -> 1073741827 x 1073741789 (15.08 ms)` |
| `challenges/c4_wiener_sweep.py` | `C4 Wiener (1024-bit, delta=0.20): 20/20 recovered (3.6 ms)` |
| `challenges/c4_wiener_sweep.py` | `C4 Wiener (1024-bit, delta=0.25): 9/20 recovered (13.6 ms)` |
| `challenges/c4_wiener_sweep.py` | `C4 Wiener (1024-bit, delta=0.28): 0/20 recovered (19.9 ms)` |
| `challenges/c4_wiener_sweep.py` | `C4 Wiener (1024-bit, delta=0.30): 0/20 recovered (36.3 ms)` |
| `challenges/c4_wiener_sweep.py` | `C4 Wiener (1024-bit, delta=0.33): 0/20 recovered (29.2 ms)` |
| `challenges/c4_wiener_sweep.py` | `C4 Wiener (1024-bit, delta=0.40): 0/20 recovered (21.3 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `C5 P-256 (b=32, m= 14): 10/10 recovered (80.8 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `C5 P-256 (b=24, m= 20): 10/10 recovered (204.1 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `C5 P-256 (b=16, m= 30): 10/10 recovered (647.2 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `C5 P-256 (b=12, m= 40): 10/10 recovered (1616.2 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `C5 P-256 (b= 8, m= 60): 10/10 recovered (5414.5 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `C5 P-256 (b= 0, m= 50): 0/10 recovered (3203.0 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `C5 P-384 (b=32, m= 14): 10/10 recovered (138.4 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `C5 P-384 (b=24, m= 20): 10/10 recovered (321.2 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `C5 P-384 (b=16, m= 30): 10/10 recovered (1069.0 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `C5 P-384 (b=12, m= 40): 10/10 recovered (2726.9 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `C5 P-384 (b= 8, m= 60): 10/10 recovered (13882.2 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `C5 P-384 (b= 0, m= 50): 0/10 recovered (4946.1 ms)` |
| `challenges/c6_ecdsa_nonce_reuse.py` | `C6 P-256: recovered=1000/1000, neg_ctrl=0/1000 (371.4 ms)` |
| `challenges/c6_ecdsa_nonce_reuse.py` | `C6 P-384: recovered=1000/1000, neg_ctrl=0/1000 (1944.7 ms)` |
| `challenges/c7_coppersmith.sage` | `C7 Coppersmith (1024-bit, known=45% of p): 0/10 factored (6925.4 ms)` |
| `challenges/c7_coppersmith.sage` | `C7 Coppersmith (1024-bit, known=50% of p): 0/10 factored (5573.3 ms)` |
| `challenges/c7_coppersmith.sage` | `C7 Coppersmith (1024-bit, known=55% of p): 10/10 factored (15903.7 ms)` |
| `challenges/c7_coppersmith.sage` | `C7 Coppersmith (1024-bit, known=60% of p): 10/10 factored (22222.2 ms)` |
| `challenges/c8_hastad_broadcast.py` | `C8 Hastad (e=3, 2048-bit): unpadded=200/200, oaep_ctrl=0/200 (3661.2 ms)` |
| `challenges/c9_crt_fault.py` | `C9 Bellcore CRT Fault (2048-bit): recovered=1000/1000, guarded_ctrl=0/1000 (6412.1 ms)` |
| `challenges/c12_shor_and_resources.py` | `C12 Shor Sim (N=15, a=7): 7/20 runs factored (97.2 ms)` |
| `challenges/c12_shor_and_resources.py` | `C12 Shor Sim (N=21, a=2): 6/20 runs factored (74.7 ms)` |
| `challenges/c12_shor_and_resources.py` | `C12 Shor Sim (N=35, a=2): 7/20 runs factored (39.8 ms)` |
| `challenges/c12_shor_and_resources.py` | `RSA-2048 Resource Estimate (Gidney & Ekerå, Quantum 5, 433, 2021): ~20M noisy qubits, ~8 hours.` |
| `challenges/c13_pqc_acvp.py` | `C13 ML-KEM (FIPS 203 keyGen ACVP): 75/75 vectors verified (76.1 ms)` |
| `challenges/c13_pqc_acvp.py` | `C13 ML-DSA (FIPS 204 keyGen ACVP): 75/75 vectors verified (83.2 ms)` |
