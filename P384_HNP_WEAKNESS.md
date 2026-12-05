# NIST P-384 ECDSA Nonce-Bias Weakness (Hidden Number Problem)

## 1. Overview & Results

In [p384_hnp_challenge.py](file:///home/akarta/Projects/0.WiP/other/p384_hnp_challenge.py), we demonstrated a full recovery of a **384-bit NIST P-384 (`secp384r1`) ECDSA private key** $d$ from **20 signatures** where each ephemeral nonce $k_i$ had a **32-bit MSB zero-bias** ($0 < k_i < 2^{352}$).

- **Lattice dimension:** $22 \times 22$ (Kannan embedding)
- **Reduction algorithm:** Pure-Python LLL ($\delta = 0.75$, `float64` Gram-Schmidt; sufficient for 32-bit bias, while smaller biases require arbitrary-precision `fpylll`/`SageMath`)
- **Runtime:** `8.15s–8.61s` per trial
- **Outcome:** `3/3` trials recovered the exact 384-bit private key $d$ (verified against all 20 signatures).

---

## 2. Why This Weakness Exists

### A. The Linear Structure of ECDSA
An ECDSA signature $(r, s)$ on message hash $h$ with private key $d$ and ephemeral nonce $k$ satisfies:
$$s \equiv k^{-1}(h + r \cdot d) \pmod{n}$$
where $n$ is the order of the P-384 base point $G$. Rearranging for $k$:
$$k \equiv s^{-1}h + s^{-1}r \cdot d \pmod{n}$$

Because $k$ is **linear** in $d$ modulo $n$, any partial knowledge of $k$ across multiple signatures yields a system of approximate modular linear equations in the single unknown $d$.

### B. Why Nonce Bias Breaks 384-Bit Security
A properly generated P-384 key has ~192-bit classical security (Pollard's rho requires $\sim 2^{192}$ operations). However, if the nonce $k_i$ is biased or partially leaked—for example:
- **MSB zero-bias** (e.g., $k_i < 2^{352}$ due to truncation, faulty bitmasking, or timing side-channels in variable-time scalar multiplication),
- **LSB bias** (e.g., weak PRNG or modular reduction bias),
- **Repeated / related nonces** ($k_1 = k_2$ or $k_2 = k_1 + \Delta$),

then each signature constrains $s_i^{-1}h_i + s_i^{-1}r_i \cdot d \pmod{n}$ to lie within a small interval of size $B \ll n$.

### C. Reduction to Shortest Vector Problem (SVP) via LLL
Setting $t_i = s_i^{-1}r_i \bmod n$ and $u_i = s_i^{-1}h_i \bmod n$, we have:
$$k_i - u_i - t_i \cdot d \equiv 0 \pmod{n}, \quad |k_i| < B$$

By constructing **Kannan's embedding lattice** of dimension $m + 2$ (for $m$ signatures) and scaling the columns so that the target vector $(k_1, \dots, k_m, d, 2^{384})$ has Euclidean norm much smaller than the Gaussian heuristic of the lattice, **LLL** (or **BKZ** for smaller biases) finds the short vector containing $d$ in polynomial time.

---

## 3. Contrast with Standard RSA-896, RSA-3072, and P-384

- **Standard P-384** (uniformly random $k \in [1, n-1]$): No lattice attack applies; remains ~192-bit secure.
- **Standard RSA-896 / RSA-3072**: Security relies on integer factorization (GNFS). RSA-896 was factored in 2026 using ~30 GPU-years on a 2,048-GPU cluster; RSA-3072 remains infeasible classically. Weaknesses only arise from implementation flaws (e.g., small $d$, shared primes, or Coppersmith-style partial key exposure).

---

## 4. Remediation

1. **Use RFC 6979 Deterministic Nonces:** Derive $k$ deterministically from $(d, h)$ via HMAC-DRBG, eliminating RNG bias and nonce reuse.
2. **Constant-Time Scalar Multiplication:** Ensure $k \cdot G$ runs in constant time so cache/timing side-channels cannot leak leading zero bits of $k$.
3. **Use a CSPRNG:** If randomized nonces are used, sample uniformly from $[1, n-1]$ without truncation or modulo-bias.
