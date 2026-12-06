# Proper Challenges Results

Generated automatically by `challenges/run_all.py`.

| Script | Observed Output |
| :--- | :--- |
| `challenges/c1_c2a_verify.py` | `[PASS] C1: RSA-896 (896 bits): PASS (21.41 ms)` |
| `challenges/c1_c2a_verify.py` | `[PASS] C2A: RSA-250 (829 bits): PASS (38.77 ms)` |
| `challenges/c2b_factoring_ladder.py` | `[INFO] C2B 35-bit (11 digits): 17183539171 -> 131101 x 131071 (0.26 ms)` |
| `challenges/c2b_factoring_ladder.py` | `[INFO] C2B 48-bit (15 digits): 281475647799167 -> 16777259 x 16777213 (0.55 ms)` |
| `challenges/c2b_factoring_ladder.py` | `[INFO] C2B 60-bit (19 digits): 1152921470247108503 -> 1073741827 x 1073741789 (6.77 ms)` |
| `challenges/c3_batch_gcd.py` | `[SKIP] challenges/c3_batch_gcd.py: skipped in --fast mode` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.20): 20/20 recovered (2.6 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.25): 9/20 recovered (13.4 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.28): 0/20 recovered (23.2 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.30): 0/20 recovered (38.0 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.33): 0/20 recovered (21.5 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.40): 0/20 recovered (20.4 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `[SKIP] challenges/c5_hnp_fpylll_grid.py: skipped in --fast mode` |
| `challenges/c6_ecdsa_nonce_reuse.py` | `[PASS] C6 P-256: recovered=1000/1000, neg_ctrl=0/1000 (263.6 ms)` |
| `challenges/c6_ecdsa_nonce_reuse.py` | `[PASS] C6 P-384: recovered=1000/1000, neg_ctrl=0/1000 (2168.2 ms)` |
| `challenges/c7_coppersmith.sage` | `[SKIP] challenges/c7_coppersmith.sage: skipped in --fast mode` |
| `challenges/c8_hastad_broadcast.py` | `[INFO] C8 Hastad (e=3, 2048-bit): unpadded=200/200, oaep_ctrl=0/200 (4193.8 ms)` |
| `challenges/c9_crt_fault.py` | `[PASS] C9 Bellcore CRT Fault (2048-bit): recovered=1000/1000, guarded_ctrl=0/1000 (5711.6 ms)` |
| `challenges/c10_bleichenbacher.py` | `[SKIP] challenges/c10_bleichenbacher.py: skipped in --fast mode` |
| `challenges/c11_ascad_pca.py` | `[INFO] C11 ASCAD 1st-Order CPA (2000 traces, byte=2): key_rank=97/256` |
| `challenges/c11_ascad_pca.py` | `[INFO] C11 ASCAD PCA-Template (50x2000 subsets): median_rank=186.0/256, shuffled_ctrl=144.5/256` |
| `challenges/c12_shor_and_resources.py` | `[PASS] C12 Shor Sim (N=15, a=7): 7/20 runs factored (84.5 ms)` |
| `challenges/c12_shor_and_resources.py` | `[PASS] C12 Shor Sim (N=21, a=2): 6/20 runs factored (50.5 ms)` |
| `challenges/c12_shor_and_resources.py` | `[PASS] C12 Shor Sim (N=35, a=2): 7/20 runs factored (37.2 ms)` |
| `challenges/c12_shor_and_resources.py` | `[INFO] RSA-2048 Resource Estimate (Gidney & Ekerå, Quantum 5, 433, 2021): ~20M noisy qubits, ~8 hours.` |
| `challenges/c13_pqc_acvp.py` | `[INFO] C13 ML-KEM (FIPS 203 keyGen ACVP): 75/75 computed-and-matched (204.5 ms)` |
| `challenges/c13_pqc_acvp.py` | `[INFO] C13 ML-DSA (FIPS 204 keyGen ACVP): 75/75 computed-and-matched (656.5 ms)` |
| `challenges/c14_common_modulus.py` | `[PASS] C14 RSA Common Modulus (2048-bit, e1=65537, e2=17): 200/200 recovered, diffmod_ctrl=0/200 (276.0 ms)` |
| `challenges/c15_pohlig_hellman.py` | `[PASS] C15 Pohlig-Hellman (57-bit smooth p): 50/50 recovered, safeprime_ctrl=0/50 (9.8 ms)` |
| `challenges/c16_invalid_curve_ecdh.py` | `[PASS] C16 Invalid-Curve ECDH (5 primes, 15-bit): 10/10 recovered, valid_ctrl=0/10 (1.0 ms)` |
| `challenges/c17_aes_gcm_nonce_reuse.py` | `[PASS] C17 AES-GCM Nonce-Reuse: recovered GHASH H & forged valid tag, unique_nonce_ctrl=0/1 (6.8 ms)` |
| `challenges/c18_cbc_padding_oracle.py` | `[PASS] C18 AES-CBC Padding Oracle: 10/10 recovered, etm_ctrl=0/10 (170.9 ms)` |
| `challenges/c19_fermat_close_primes.py` | `[PASS] C19 Fermat Close-Prime (2048-bit): 10/10 factored, random_ctrl=0/10 (5475.3 ms)` |
| `challenges/c20_franklin_reiter.py` | `[PASS] C20 Franklin-Reiter (2048-bit, e=3): 50/50 recovered, unrelated_ctrl=0/50 (45.7 ms)` |
| `challenges/c21_mt19937_clone.py` | `[INFO] C21 MT19937 State Clone: 100/100 future 32-bit outputs predicted, csprng_ctrl=0/100 (4.04 ms)` |
| `challenges/c22_hash_length_extension.py` | `[INFO] C22 SHA-256 Length-Extension: 20/20 forged, hmac_ctrl=0/20 (4.93 ms)` |
| `challenges/c23_e3_sig_forgery.py` | `[INFO] C23 e=3 Sig Forgery (2048-bit): lax=20/20, strict_ctrl=0/20 (182.1 ms)` |
| `challenges/c24_lwe_bkz_ladder.py` | `[SKIP] challenges/c24_lwe_bkz_ladder.py: skipped in --fast mode` |
| `challenges/c25_sha1_space_probes.py` | `[INFO] C25 Space Probes: diff(1r=2.9/32, 80r=80.4/160) | ANF deg(1r=6, 4r=8/8) | Grover(N=1024)=25 iters, p=0.999, ctrl_p=0.0010 (1.5 ms)` |
