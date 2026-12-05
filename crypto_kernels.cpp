#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <vector>

// 64-bit modular multiplication & exponentiation using __uint128_t
static inline uint64_t mul_mod(uint64_t a, uint64_t b, uint64_t mod) {
    return static_cast<uint64_t>((static_cast<unsigned __int128>(a) * b) % mod);
}

uint64_t pow_mod(uint64_t base, uint64_t exp, uint64_t mod) {
    uint64_t res = 1;
    base %= mod;
    while (exp > 0) {
        if (exp & 1) res = mul_mod(res, base, mod);
        base = mul_mod(base, base, mod);
        exp >>= 1;
    }
    return res;
}

// Quadratic/GNFS-style log-norm line-sieve kernel over [0, sieve_len)
size_t line_sieve_kernel(uint64_t N, uint64_t start_x, size_t sieve_len,
                         const std::vector<uint32_t>& primes) {
    std::vector<uint8_t> log_acc(sieve_len, 0);
    for (uint32_t p : primes) {
        uint8_t lp = static_cast<uint8_t>(std::round(std::log2(p)));
        uint64_t rem = start_x % p;
        for (size_t i = (rem == 0 ? 0 : p - rem); i < sieve_len; i += p) {
            log_acc[i] += lp;
        }
    }
    // Count candidates exceeding smoothness threshold
    size_t hits = 0;
    uint8_t threshold = static_cast<uint8_t>(std::log2(N) * 0.45);
    for (size_t i = 0; i < sieve_len; ++i) {
        if (log_acc[i] >= threshold) ++hits;
    }
    return hits;
}

int main() {
    // 1. Benchmark 64-bit modular exponentiation kernel
    constexpr size_t N_OPS = 200000;
    uint64_t mod = 0xFFFFFFFFFFFFFFC5ULL;  // largest 64-bit prime
    uint64_t acc = 0;
    auto t0 = std::chrono::high_resolution_clock::now();
    for (size_t i = 0; i < N_OPS; ++i) {
        acc ^= pow_mod(0x123456789ABCDEF0ULL + i, 65537ULL, mod);
    }
    auto t1 = std::chrono::high_resolution_clock::now();
    double ms_modexp = std::chrono::duration<double, std::milli>(t1 - t0).count();
    std::cout << "ModExp Kernel: " << N_OPS << " x 64-bit modexp (e=65537) in "
              << ms_modexp << " ms (sink=" << acc << ")\n";

    // 2. Benchmark line-sieve kernel (1M interval, primes < 500)
    std::vector<uint32_t> primes;
    for (uint32_t p = 2; p < 500; ++p) {
        bool ok = true;
        for (uint32_t d = 2; d * d <= p; ++d)
            if (p % d == 0) { ok = false; break; }
        if (ok) primes.push_back(p);
    }
    constexpr size_t SIEVE_LEN = 1 << 20;
    auto t2 = std::chrono::high_resolution_clock::now();
    size_t hits = line_sieve_kernel(17183539171ULL, 131086ULL, SIEVE_LEN, primes);
    auto t3 = std::chrono::high_resolution_clock::now();
    double ms_sieve = std::chrono::duration<double, std::milli>(t3 - t2).count();
    std::cout << "Line-Sieve Kernel: " << SIEVE_LEN << " elements (" << primes.size()
              << " primes) in " << ms_sieve << " ms (hits=" << hits << ")\n";

    // 3. End-to-end RSA challenge decryption using pow_mod kernel
    // 64-bit semiprime N = 1000000007 * 1000000009, e = 65537
    uint64_t p = 1000000007ULL, q = 1000000009ULL;
    uint64_t N = p * q;
    uint64_t phi = (p - 1) * (q - 1);
    uint64_t e = 65537ULL;
    // Extended GCD for d = e^-1 mod phi
    int64_t t = 0, newt = 1, r = static_cast<int64_t>(phi), newr = static_cast<int64_t>(e);
    while (newr != 0) {
        int64_t quot = r / newr;
        int64_t tmp_t = t - quot * newt; t = newt; newt = tmp_t;
        int64_t tmp_r = r - quot * newr; r = newr; newr = tmp_r;
    }
    uint64_t d = static_cast<uint64_t>(t < 0 ? t + static_cast<int64_t>(phi) : t);
    uint64_t pt = 0x43525950544FULL;  // "CRYPTO"
    uint64_t ct = pow_mod(pt, e, N);
    uint64_t dec = pow_mod(ct, d, N);
    std::cout << "RSA Decrypt Kernel: ct=" << ct << " -> dec=0x" << std::hex << dec
              << std::dec << (dec == pt ? " (MATCH)" : " (MISMATCH)") << "\n";
    return 0;
}
