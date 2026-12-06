#include <array>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <string>

static inline uint32_t rotl(uint32_t x, int n) { return (x << n) | (x >> (32 - n)); }

void sha1_block(const uint8_t* blk, uint32_t h[5]) {
    uint32_t w[80];
    for (int i = 0; i < 16; ++i) {
        w[i] = (uint32_t(blk[4 * i]) << 24) | (uint32_t(blk[4 * i + 1]) << 16) |
               (uint32_t(blk[4 * i + 2]) << 8) | uint32_t(blk[4 * i + 3]);
    }
    for (int i = 16; i < 80; ++i) w[i] = rotl(w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16], 1);
    uint32_t a = h[0], b = h[1], c = h[2], d = h[3], e = h[4];
    for (int i = 0; i < 80; ++i) {
        uint32_t f, k;
        if (i < 20)      { f = (b & c) | ((~b) & d); k = 0x5A827999; }
        else if (i < 40) { f = b ^ c ^ d;            k = 0x6ED9EBA1; }
        else if (i < 60) { f = (b & c) | (b & d) | (c & d); k = 0x8F1BBCDC; }
        else             { f = b ^ c ^ d;            k = 0xCA62C1D6; }
        uint32_t temp = rotl(a, 5) + f + e + k + w[i];
        e = d; d = c; c = rotl(b, 30); b = a; a = temp;
    }
    h[0] += a; h[1] += b; h[2] += c; h[3] += d; h[4] += e;
}

int main() {
    // NIST P-256 seed: c49d3608 86e70493 6a6678e1 139d26b7 819f7e90
    constexpr uint32_t TARGET_H0 = 0xc49d3608U;
    constexpr uint64_t N_HASHES = 20000000ULL;  // 20M SHA-1 evaluations across OpenMP threads
    uint64_t hits = 0;

    auto t0 = std::chrono::high_resolution_clock::now();
    #pragma omp parallel for reduction(+:hits)
    for (uint64_t i = 0; i < N_HASHES; ++i) {
        uint8_t blk[64]{};
        std::memcpy(blk, "Jerry gave me a ", 16);
        std::memcpy(blk + 16, &i, 8);
        blk[24] = 0x80;
        blk[63] = 24 * 8;
        uint32_t h[5] = {0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0};
        sha1_block(blk, h);
        if (h[0] == TARGET_H0) ++hits;
    }
    double sec = std::chrono::duration<double>(std::chrono::high_resolution_clock::now() - t0).count();
    double rate = N_HASHES / sec;
    std::cout << "SHA-1 Preimage Bench: " << N_HASHES << " hashes in " << sec << " s ("
              << (rate / 1e6) << " MH/s), 32-bit prefix hits=" << hits << "\n";
    return 0;
}
