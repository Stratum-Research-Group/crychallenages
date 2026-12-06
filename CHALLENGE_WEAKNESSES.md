# Cryptographic Weaknesses & Remediations (`C14`–`C24` & NIST Seeds)

| ID | Weakness | Root Cause | Remediation |
| :--- | :--- | :--- | :--- |
| `C14` | RSA Common Modulus | Encrypting the same $m$ under $(N, e_1)$ and $(N, e_2)$ with $\gcd(e_1, e_2)=1$ | Never share $N$ across keypairs; always use **RSA-OAEP** |
| `C15` | Smooth-Order Discrete Log | $p-1$ factors into small primes (Pohlig-Hellman + BSGS) | Use safe primes ($p = 2q + 1$) or prime-order curves |
| `C16` | Invalid-Curve ECDH | Server skips point-on-curve validation ($y^2 \equiv x^3 + ax + b \pmod p$) | Validate point-on-curve & subgroup order, or use **X25519** |
| `C17` | AES-GCM Nonce Reuse | Reusing a 96-bit nonce leaks $H \in \text{GF}(2^{128})$ and allows tag forgery | Never reuse nonces; use **AES-GCM-SIV** or CSPRNG/counter |
| `C18` | AES-CBC Padding Oracle | Decryption leaks PKCS#7 padding validity | Use AEAD (**AES-GCM** / **ChaCha20-Poly1305**) or Encrypt-then-MAC |
| `C19` | Fermat Close-Prime RSA | $\|p - q\| < N^{0.25}$ allows $O(1)$ factorization | Sample $p, q$ independently via CSPRNG |
| `C20` | Franklin-Reiter ($e=3$) | Related messages $m$ and $m + \Delta$ under $e=3$ | Use **RSA-OAEP** and $e = 65537$ |
| `C21` | MT19937 State Cloning | Non-cryptographic PRNG (`random.Random`) is invertible from 624 outputs | Use `secrets` / `os.urandom` |
| `C22` | SHA-256 Length Extension | Merkle-Damgård `H(key \|\| msg)` allows appending data without `key` | Use **HMAC-SHA256** or **SHA-3 / KMAC** |
| `C23` | $e=3$ Signature Forgery | Lax PKCS#1 v1.5 verifier ignores trailing bytes | Use **RSA-PSS** or strict PKCS#1 v1.5 parsing + $e = 65537$ |
| `C24` | Low-Noise LWE | Small dimension/noise ($n \le 40, \sigma=1$) falls to BKZ-20 | Use standardized **ML-KEM** ($n \ge 512$, module-LWE) |
| NIST Seeds | Unverifiable Curve Seeds | SHA-1 preimages of P-192..P-521 seeds are undisclosed | Prefer **Curve25519 / Ed25519** or **Brainpool** |
