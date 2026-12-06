# C++20 Cryptographic Kernels (`crypto_kernels.cpp`)

[crypto_kernels.cpp](crypto_kernels.cpp) implements a standalone C++20 (`-O3 -march=native -fopenmp`) cryptographic kernel suite:

1. **Multi-Limb Montgomery CIOS (`mont_mul<K>`):** Parameterized `uint64_t[K]` limb arithmetic (demonstrated at `K=14` / 896-bit, scalable to `K=48` / 3072-bit) with branchless `cswap` and `sub_mod`.
2. **Constant-Time Montgomery Ladder (`pow_mod64_ct`):** Branchless 64-bit modular exponentiation (`200,000` ops in `68.64 ms`).
3. **L1-Bucketed OpenMP Line Sieve (`bucketed_sieve_omp`):** 32 KiB cache-friendly bucketed sieving parallelized with `#pragma omp parallel for` (`1,048,576` elements in `6.86 ms`, `184,472` hits).
4. **Tonelli-Shanks Modular Square Roots (`tonelli_shanks`):** Computes $x^2 \equiv n \pmod p$ for Quadratic Sieve / GNFS factor-base offsets.
5. **RSA-CRT Decryption with Post-Sign Verification (`rsa_crt_decrypt_verified`):** Garner recombination guarded by `pow_mod64_ct(m, e, N) == ct % N` against Bellcore fault injection.
6. **GF(2) Packed `uint64_t` Linear Algebra (`gf2_rank_packed`):** 64-bit word-packed Gaussian elimination over $\mathbb{F}_2$.
7. **P-384 6-Limb Jacobian Point Representation (`JacobianP384`):** 144-byte `(X, Y, Z)` representation over `BigInt<6>` with `ec_dbl_p384_mont`.
8. **CUDA Batch ModExp (`batch_modexp.cu`):** Warp/thread-parallel 64-bit constant-time `batch_pow_mod64_ct` kernel.
9. **Python `ctypes` Bindings (`kernels_ctypes.py`):** Exposes `c_pow_mod64_ct`, `c_tonelli_shanks`, and `c_rsa_crt_decrypt_verified` via `libcrypto_kernels.so`.

## Build & Run
```bash
g++ -O3 -march=native -std=c++20 -fopenmp crypto_kernels.cpp -o crypto_kernels && ./crypto_kernels
g++ -O3 -march=native -std=c++20 -fopenmp -shared -fPIC crypto_kernels.cpp -o libcrypto_kernels.so && python3 kernels_ctypes.py
/opt/cuda/bin/nvcc -O3 batch_modexp.cu -o batch_modexp && ./batch_modexp
```

## CPU vs. GPU (`pow_mod64_ct` & SHA-1) Benchmarks
- **`pow_mod64_ct` CPU (Ryzen 5 7600X, single-thread):** `200,000` ops in `68.64 ms` (~`2.91M` ops/sec)
- **`pow_mod64_ct` GPU (RTX 5060 Ti, `batch_modexp.cu`):** `1,048,576` ops in `146.95 ms` (~`7.14M` ops/sec)
- **SHA-1 Preimage CPU (`nist_seed_bench.cpp`, Ryzen 5 7600X OpenMP):** `20,000,000` hashes in `0.916 s` (`21.84 MH/s`) — standalone throughput benchmark for undisclosed NIST P-192..P-521 curve-seed preimages.
- **SHA-1 Preimage GPU (`nist_seed_bench.cu`, RTX 5060 Ti `sm_120` + `LOP3.B32`):** `4,294,967,296` ($2^{32}$) hashes in `0.342 s` (`12.55 GH/s`) — standalone throughput benchmark (not a challenge or defense).
- **Turbo Multi-Challenge GPU (`crymeariver_turbo_challenges.cu`, RTX 5060 Ti `sm_120`):** `1,048,576 x 64-bit` CT `pow_mod` in `4.98 ms` (~`210M ops/sec`); 60-bit parallel Pollard's rho (`65,536` walks) in `44.23 ms`.
- **Turbo SHA-1 (`crymeariver_turbo_sha1.cu`, precomputed rounds 0–3):** `4,294,967,296` hashes in `0.352 s` (`12.19 GH/s`).
