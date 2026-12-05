# C++20 Cryptographic Kernels (`crypto_kernels.cpp`)

## 1. Architecture & Components

[crypto_kernels.cpp](crypto_kernels.cpp) implements three core primitives in standalone C++20 (`-O3 -march=native`):

1. **64-Bit Modular Exponentiation (`mul_mod`, `pow_mod`):**
   - Uses `__uint128_t` for overflow-free 64-bit modular multiplication `(a * b) % mod` and binary square-and-multiply exponentiation.
   - **Observed benchmark:** `200,000` 64-bit modular exponentiations (`e = 65537`) in `8.82 ms`.
2. **Quadratic / GNFS-Style Line-Sieve Kernel (`line_sieve_kernel`):**
   - Accumulates `uint8_t` $\lfloor \log_2 p \rceil$ weights across a 1M-element (`1 << 20`) interval for all primes $p < 500$ and filters candidates exceeding the smoothness threshold.
   - **Observed benchmark:** `1,048,576` elements (`95` primes) in `1.34 ms` (`184,472` candidates).
3. **End-to-End RSA Decryption:**
   - Computes $d = e^{-1} \bmod \phi(N)$ via extended GCD and verifies $c^d \bmod N = m$ (`0x43525950544f` / `"CRYPTO"`).

### Build & Run
```bash
g++ -O3 -march=native -std=c++20 crypto_kernels.cpp -o crypto_kernels && ./crypto_kernels
```

---

## 2. Eight Improvements & Implementation Roadmap

1. **Multi-Limb Montgomery Multiplication (512–4096-bit):**
   - *Why:* `__uint128_t` is limited to 64-bit moduli.
   - *Implementation:* Represent integers as `uint64_t[K]` limbs (e.g., `K=14` for RSA-896, `K=48` for RSA-3072) and replace `% mod` with Montgomery CIOS reduction (`R = 2^{64K}`).
2. **Constant-Time Montgomery Ladder (`pow_mod_ct`):**
   - *Why:* Branching on `if (exp & 1)` leaks exponent bits via timing/branch-predictor side-channels.
   - *Implementation:* Use branchless conditional swaps (`cswap` via bitmasks) on `(R0, R1)` in every bit iteration.
3. **Bucket Sieving + OpenMP / AVX-512 Parallelism:**
   - *Why:* Line-sieving over large factor bases ($p > L1\text{ cache}$) suffers cache misses.
   - *Implementation:* Partition the sieve interval into L1-sized chunks (32 KiB) and parallelize across CPU cores with `#pragma omp parallel for`.
4. **Tonelli-Shanks Modular Square Roots:**
   - *Why:* Real Quadratic Sieve / GNFS needs $x^2 \equiv N \pmod p$ to find exact sieve starting offsets.
   - *Implementation:* Precompute $r_1, r_2 \equiv \pm \sqrt{N} \pmod p$ once per prime $p$ in the factor base.
5. **RSA-CRT Decryption with Post-Sign Verification:**
   - *Why:* CRT speeds up decryption/signing by $\sim 4\times$, but is vulnerable to Bellcore fault injection.
   - *Implementation:* Compute $m_p = c^{d_p} \bmod p$, $m_q = c^{d_q} \bmod q$, recombine via Garner's formula, and verify `pow_mod(m, e, N) == c` before returning.
6. **GF(2) Block Lanczos / Wiedemann Linear Algebra:**
   - *Why:* Dense Gaussian elimination over $\mathbb{F}_2$ is $O(M^3)$ and bottlenecks large sieves.
   - *Implementation:* Pack 64 rows into `uint64_t` words and use sparse matrix-vector products for $O(M^2)$ dependency finding.
7. **P-384 Jacobian Point-Multiplication Kernel:**
   - *Why:* Affine EC point addition requires a modular inverse per step.
   - *Implementation:* Implement 6-limb (384-bit) Jacobian coordinates `(X, Y, Z)` with Co-Z / Montgomery-ladder scalar multiplication, deferring inversion to a single `Z^-1` at the end.
8. **CUDA / Triton Batch ModExp Kernel:**
   - *Why:* Independent `pow_mod` or ECM curves scale linearly across GPU SMs.
   - *Implementation:* Map one 32-bit/64-bit-limb Montgomery `pow_mod` per CUDA warp using warp-shuffle carry propagation.
