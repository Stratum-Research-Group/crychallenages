# Proper Challenges Results

Generated automatically by `challenges/run_all.py`.

| Script | Observed Output |
| :--- | :--- |
| `challenges/c1_c2a_verify.py` | `[PASS] C1: RSA-896 (896 bits): PASS (31.41 ms)` |
| `challenges/c1_c2a_verify.py` | `[PASS] C2A: RSA-250 (829 bits): PASS (22.38 ms)` |
| `challenges/c2b_factoring_ladder.py` | `[INFO] C2B 35-bit (11 digits): 17183539171 -> 131101 x 131071 (0.15 ms)` |
| `challenges/c2b_factoring_ladder.py` | `[INFO] C2B 48-bit (15 digits): 281475647799167 -> 16777259 x 16777213 (0.33 ms)` |
| `challenges/c2b_factoring_ladder.py` | `[INFO] C2B 60-bit (19 digits): 1152921470247108503 -> 1073741827 x 1073741789 (3.93 ms)` |
| `challenges/c3_batch_gcd.py` | `[SKIP] challenges/c3_batch_gcd.py: skipped in --fast mode` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.20): 20/20 recovered (2.7 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.25): 9/20 recovered (28.4 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.28): 0/20 recovered (36.8 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.30): 0/20 recovered (21.2 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.33): 0/20 recovered (40.6 ms)` |
| `challenges/c4_wiener_sweep.py` | `[PASS] C4 Wiener (1024-bit, delta=0.40): 0/20 recovered (46.0 ms)` |
| `challenges/c5_hnp_fpylll_grid.py` | `[SKIP] challenges/c5_hnp_fpylll_grid.py: skipped in --fast mode` |
| `challenges/c6_ecdsa_nonce_reuse.py` | `[PASS] C6 P-256: recovered=1000/1000, neg_ctrl=0/1000 (670.6 ms)` |
| `challenges/c6_ecdsa_nonce_reuse.py` | `[PASS] C6 P-384: recovered=1000/1000, neg_ctrl=0/1000 (2519.1 ms)` |
| `challenges/c7_coppersmith.sage` | `[SKIP] challenges/c7_coppersmith.sage: skipped in --fast mode` |
| `challenges/c8_hastad_broadcast.py` | `[INFO] C8 Hastad (e=3, 2048-bit): unpadded=200/200, oaep_ctrl=0/200 (4737.4 ms)` |
| `challenges/c9_crt_fault.py` | `[PASS] C9 Bellcore CRT Fault (2048-bit): recovered=1000/1000, guarded_ctrl=0/1000 (7347.6 ms)` |
| `challenges/c10_bleichenbacher.py` | `[PASS] C10 Bleichenbacher (1024-bit): 5/5 recovered | queries median=33722, max=33751 (525815.6 ms)` |
| `challenges/c11_ascad_pca.py` | `[INFO] C11 ASCAD 1st-Order CPA (2000 traces, byte=2): key_rank=97/256` |
| `challenges/c11_ascad_pca.py` | `[INFO] C11 ASCAD PCA-Template (50x2000 subsets): median_rank=186.0/256, shuffled_ctrl=144.5/256` |
| `challenges/c12_shor_and_resources.py` | `[PASS] C12 Shor Sim (N=15, a=7): 7/20 runs factored (82.5 ms)` |
| `challenges/c12_shor_and_resources.py` | `[PASS] C12 Shor Sim (N=21, a=2): 6/20 runs factored (44.3 ms)` |
| `challenges/c12_shor_and_resources.py` | `[PASS] C12 Shor Sim (N=35, a=2): 7/20 runs factored (36.2 ms)` |
| `challenges/c12_shor_and_resources.py` | `[INFO] RSA-2048 Resource Estimate (Gidney & Ekerå, Quantum 5, 433, 2021): ~20M noisy qubits, ~8 hours.` |
| `challenges/c13_pqc_acvp.py` | `[INFO] C13 ML-KEM (FIPS 203 keyGen ACVP): 75/75 computed-and-matched (219.8 ms)` |
| `challenges/c13_pqc_acvp.py` | `[INFO] C13 ML-DSA (FIPS 204 keyGen ACVP): 75/75 computed-and-matched (649.6 ms)` |
| `challenges/c14_common_modulus.py` | `[PASS] C14 RSA Common Modulus (2048-bit, e1=65537, e2=17): 200/200 recovered, diffmod_ctrl=0/200 (196.5 ms)` |
| `challenges/c15_pohlig_hellman.py` | `[PASS] C15 Pohlig-Hellman (57-bit smooth p): 50/50 recovered, safeprime_ctrl=0/50 (50.3 ms)` |
| `challenges/c16_invalid_curve_ecdh.py` | `[PASS] C16 Invalid-Curve ECDH (5 primes, 15-bit): 10/10 recovered, valid_ctrl=0/10 (1.0 ms)` |
| `challenges/c17_aes_gcm_nonce_reuse.py` | `[PASS] C17 AES-GCM Nonce-Reuse: recovered GHASH H & forged valid tag, unique_nonce_ctrl=0/10 (23.2 ms)` |
| `challenges/c18_cbc_padding_oracle.py` | `[PASS] C18 AES-CBC Padding Oracle: 10/10 recovered, etm_ctrl=0/10 (211.7 ms)` |
| `challenges/c19_fermat_close_primes.py` | `[PASS] C19 Fermat Close-Prime (2048-bit): 10/10 factored, random_ctrl=0/10 (5201.6 ms)` |
| `challenges/c20_franklin_reiter.py` | `[PASS] C20 Franklin-Reiter (2048-bit, e=3): 50/50 recovered, unrelated_ctrl=0/50 (45.1 ms)` |
| `challenges/c21_mt19937_clone.py` | `[INFO] C21 MT19937 State Clone: 100/100 future 32-bit outputs predicted, csprng_ctrl=0/100 (12.06 ms)` |
| `challenges/c22_hash_length_extension.py` | `[INFO] C22 SHA-256 Length-Extension: 20/20 forged, hmac_ctrl=0/20 (7.13 ms)` |
| `challenges/c23_e3_sig_forgery.py` | `[INFO] C23 e=3 Sig Forgery (2048-bit): lax=20/20, strict_ctrl=0/20 (195.0 ms)` |
| `challenges/c24_lwe_bkz_ladder.py` | `[SKIP] challenges/c24_lwe_bkz_ladder.py: skipped in --fast mode` |
| `challenges/c25_sha1_space_probes.py` | `[INFO] C25 Space Probes: diff(1r=2.9/32, 80r=80.4/160) | ANF deg(1r=6, 4r=8/8) | Grover(N=1024)=25 iters, p=0.999, ctrl_p=0.0010 (2.2 ms)` |
| `challenges/c26_boneh_durfee.sage` | `[INFO] C26 Boneh-Durfee (512-bit, delta=0.27): 3/3 algebraic relation verified (123.4 ms)` |
| `challenges/c27_kocher_timing.py` | `[INFO] C27 Kocher Timing (521-bit modexp): hw=1 avg=856 ns vs hw=16 avg=20562 ns (ratio=24.03x, secret_avg=14648 ns)` |
| `challenges/c28_ecdsa_lcg_nonces.py` | `[PASS] C28 ECDSA LCG Nonces (P-256, 3 sigs): 10/10 recovered (55.0 ms)` |
