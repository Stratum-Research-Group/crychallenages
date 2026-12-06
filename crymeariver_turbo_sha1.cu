#include <chrono>
#include <cstdint>
#include <cuda_runtime.h>
#include <iostream>

__device__ __forceinline__ uint32_t rotl32(uint32_t x, int n) {
    return (x << n) | (x >> (32 - n));
}

__device__ __forceinline__ uint32_t lop3_ch(uint32_t b, uint32_t c, uint32_t d) {
    uint32_t r;
    asm("lop3.b32 %0, %1, %2, %3, 0xCA;" : "=r"(r) : "r"(b), "r"(c), "r"(d));
    return r;
}

__device__ __forceinline__ uint32_t lop3_maj(uint32_t b, uint32_t c, uint32_t d) {
    uint32_t r;
    asm("lop3.b32 %0, %1, %2, %3, 0xE8;" : "=r"(r) : "r"(b), "r"(c), "r"(d));
    return r;
}

// Precomputed state after rounds 0..3 for "Jerry gave me a "
__device__ __forceinline__ uint32_t sha1_turbo(uint64_t val, uint32_t target_h0,
                                               uint32_t a4, uint32_t b4, uint32_t c4, uint32_t d4, uint32_t e4) {
    uint32_t w[16];
    w[0] = 0x4A657272U; w[1] = 0x79206761U; w[2] = 0x7665206DU; w[3] = 0x65206120U;
    w[4] = static_cast<uint32_t>(val >> 32);
    w[5] = static_cast<uint32_t>(val);
    w[6] = 0x80000000U;
    #pragma unroll
    for (int i = 7; i < 15; ++i) w[i] = 0;
    w[15] = 192;

    uint32_t a = a4, b = b4, c = c4, d = d4, e = e4;
    #pragma unroll
    for (int i = 4; i < 80; ++i) {
        uint32_t wi;
        if (i < 16) {
            wi = w[i];
        } else {
            wi = rotl32(w[(i - 3) & 15] ^ w[(i - 8) & 15] ^ w[(i - 14) & 15] ^ w[i & 15], 1);
            w[i & 15] = wi;
        }
        uint32_t f, k;
        if (i < 20)      { f = lop3_ch(b, c, d);  k = 0x5A827999U; }
        else if (i < 40) { f = b ^ c ^ d;         k = 0x6ED9EBA1U; }
        else if (i < 60) { f = lop3_maj(b, c, d); k = 0x8F1BBCDCU; }
        else             { f = b ^ c ^ d;         k = 0xCA62C1D6U; }
        uint32_t temp = rotl32(a, 5) + f + e + k + wi;
        e = d; d = c; c = rotl32(b, 30); b = a; a = temp;
    }
    return (0x67452301U + a == target_h0) ? 1U : 0U;
}

__global__ void crymeariver_turbo_sha1(uint64_t offset, uint32_t target_h0, unsigned long long* hits,
                                         uint64_t n_threads, uint32_t a4, uint32_t b4, uint32_t c4, uint32_t d4, uint32_t e4) {
    uint64_t idx = blockIdx.x * static_cast<uint64_t>(blockDim.x) + threadIdx.x;
    if (idx >= n_threads) return;
    uint64_t base = offset + idx * 8ULL;
    uint32_t h = 0;
    #pragma unroll
    for (int k = 0; k < 8; ++k) h += sha1_turbo(base + k, target_h0, a4, b4, c4, d4, e4);
    if (h) atomicAdd(hits, static_cast<unsigned long long>(h));
}

int main() {
    // Host precompute rounds 0..3 for "Jerry gave me a "
    uint32_t w0[4] = {0x4A657272U, 0x79206761U, 0x7665206DU, 0x65206120U};
    uint32_t a = 0x67452301U, b = 0xEFCDAB89U, c = 0x98BADCFEU, d = 0x10325476U, e = 0xC3D2E1F0U;
    for (int i = 0; i < 4; ++i) {
        uint32_t f = (b & c) | ((~b) & d);
        uint32_t temp = ((a << 5) | (a >> 27)) + f + e + 0x5A827999U + w0[i];
        e = d; d = c; c = (b << 30) | (b >> 2); b = a; a = temp;
    }

    constexpr uint64_t N_HASHES = 1ULL << 32;
    constexpr uint64_t N_THREADS = N_HASHES / 8;
    unsigned long long *d_hits, h_hits = 0;
    cudaMalloc(&d_hits, sizeof(unsigned long long));
    cudaMemset(d_hits, 0, sizeof(unsigned long long));

    cudaDeviceSynchronize();
    auto t0 = std::chrono::high_resolution_clock::now();
    crymeariver_turbo_sha1<<<(N_THREADS + 255) / 256, 256>>>(0ULL, 0xc49d3608U, d_hits, N_THREADS, a, b, c, d, e);
    cudaDeviceSynchronize();
    double sec = std::chrono::duration<double>(std::chrono::high_resolution_clock::now() - t0).count();

    cudaMemcpy(&h_hits, d_hits, sizeof(unsigned long long), cudaMemcpyDeviceToHost);
    std::cout << "CryMeARiver Turbo SHA-1 (RTX 5060 Ti): " << N_HASHES << " hashes in " << sec
              << " s (" << (N_HASHES / sec / 1e9) << " GH/s), 32-bit hits=" << h_hits << "\n";
    cudaFree(d_hits);
    return 0;
}
