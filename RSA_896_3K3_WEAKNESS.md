# RSA-896 & RSA-3072 (3k3) Weaknesses and Remediation

## 1. Overview & Results

In [rsa896_3k3_challenges.py](rsa896_3k3_challenges.py), we verified and demonstrated three RSA scenarios:

1. **Official RSA-896 Factor Verification:** Verified `RSA_896_P * RSA_896_Q == RSA_896_N` (896-bit modulus factored on September 19, 2026 via GPU CADO-NFS, ~30 GPU-years on 2,048 GPUs; see [saweis.net/posts/rsa-896](https://saweis.net/posts/rsa-896) and [postquantum.com](https://postquantum.com/security-pqc/rsa-896-factored-claude-gpus/)) and primality of both 448-bit factors.
2. **RSA-3072 (3k3) Shared-Prime GCD Demo:** Recovered a 1536-bit shared prime from two deliberately weakened 3072-bit moduli via `math.gcd(N1, N2)` in `0.0145 ms`.
3. **RSA-896 Wiener's Small-$d$ Demo:** Recovered a synthetic 200-bit private exponent $d$ on `RSA_896_N` via continued fractions in `0.12 ms` and verified round-trip decryption.

---

## 2. Why These Weaknesses Exist

### A. Insufficient Key Size (RSA-896)
- **Root cause:** Integer factorization complexity scales sub-exponentially with the General Number Field Sieve (GNFS). At 896 bits (~270 decimal digits), the modulus is within reach of large GPU clusters (~30 GPU-years on 2,048 GPUs).
- **Impact:** Any data encrypted or signed under RSA-896 (or RSA-1024) is vulnerable to retrospective decryption or key forgery by well-resourced attackers.

### B. Shared Prime Factors (`gcd(N1, N2) != 1`)
- **Root cause:** Poor entropy during key generation (e.g., embedded/IoT devices booting with predictable PRNG state) causes two different RSA keys $N_1 = p \cdot q_1$ and $N_2 = p \cdot q_2$ to share a prime $p$.
- **Impact:** Unlike factoring a single modulus, computing $\gcd(N_1, N_2)$ takes microseconds even for 3072-bit or 4096-bit keys, immediately breaking both keys.

### C. Small Private Exponent ($d < N^{0.25} / 3$, Wiener's Attack)
- **Root cause:** Choosing a small $d$ to speed up RSA decryption/signing forces $e$ to be large ($e \cdot d \equiv 1 \pmod{\phi(N)}$). Because $\phi(N) \approx N$, we have:
  $$\left|\frac{e}{N} - \frac{k}{d}\right| < \frac{1}{2d^2}$$
- **Impact:** By Legendre's theorem, $k/d$ appears as a convergent in the continued fraction expansion of $e/N$, allowing $d$ (and $\phi(N)$) to be recovered in polynomial time regardless of whether $N$ is 896 bits or 3072 bits.

---

## 3. How to Address Them

1. **Use $\ge$ 2048-bit (preferably 3072-bit) RSA or migrate to ECC / PQC:** Retire RSA-896 and RSA-1024. Use RSA-3072 for 128-bit classical security, or migrate to P-256/P-384/Ed25519 and ML-KEM/ML-DSA.
2. **Use a CSPRNG for Prime Generation:** Always seed prime generation from `/dev/urandom` / `getrandom()` (or hardware TRNG) after sufficient boot entropy is available, preventing shared primes.
3. **Use Standard Public Exponent $e = 65537$:** Never pick a small private exponent $d$. Using $e = 65537$ ($2^{16} + 1$) keeps encryption/verification fast while ensuring $d \approx N$, completely preventing Wiener's and Boneh-Durfee attacks.
