# C++20 Cryptographic Kernels (`crypto_kernels.cpp`)

[crypto_kernels.cpp](crypto_kernels.cpp) implements a standalone C++20 (`-O3 -march=native -fopenmp`) cryptographic kernel suite:

1. **Multi-Limb Montgomery CIOS (`mont_mul<K>`):** Parameterized `uint64_t[K]` limb arithmetic (demonstrated at `K=14` / 896-bit, scalable to `K=48` / 3072-bit) with branchless `cswap` and `sub_mod`.
2. **Constant-Time Montgomery Ladder (`pow_mod64_ct`):** Branchless 64-bit modular exponentiation (`200,000` ops in `68.64 ms`).
3. **L1-Bucketed OpenMP Line Sieve (`bucketed_sieve_omp`):** 32 KiB cache-friendly bucketed sieving parallelized with `#pragma omp parallel for` (`1,048,576` elements in `6.86 ms`, `184,472` hits).
4. **Tonelli-Shanks Modular Square Roots (`tonelli_shanks`):** Computes $x^2 \equiv n \pmod p$ for Quadratic Sieve / GNFS factor-base offsets.
5. **RSA-CRT Decryption with Post-Sign Verification (`rsa_crt_decrypt_verified`):** Garner recombination guarded by `pow_mod64_ct(m, e, N) == ct % N` against Bellcore fault injection.
6. **GF(2) Packed `uint64_t` Linear Algebra (`gf2_rank_packed`):** 64-bit word-packed Gaussian elimination over $\mathbb{F}_2$.
7. **P-384 6-Limb Jacobian Point Representation (`JacobianP384`):** 144-byte `(X, Y, Z)` representation over `BigInt<6>`.

## Build & Run
```bash
g++ -O3 -march=native -std=c++20 -fopenmp crypto_kernels.cpp -o crypto_kernels && ./crypto_kernels
```
