#include <chrono>
#include <cstdint>
#include <cuda_runtime.h>
#include <iostream>

__device__ __forceinline__ uint32_t rotl32(uint32_t x, int n) {
    return (x << n) | (x >> (32 - n));
}

__global__ void sha1_bench_kernel(uint64_t offset, uint32_t target_h0, unsigned long long* hits, uint64_t n) {
    uint64_t idx = blockIdx.x * static_cast<uint64_t>(blockDim.x) + threadIdx.x;
    if (idx >= n) return;
    uint64_t val = offset + idx;

    uint32_t w[80];
    w[0] = 0x4A657272U; // "Jerr"
    w[1] = 0x79206761U; // "y ga"
    w[2] = 0x7665206DU; // "ve m"
    w[3] = 0x65206120U; // "e a "
    w[4] = static_cast<uint32_t>(val >> 32);
    w[5] = static_cast<uint32_t>(val);
    w[6] = 0x80000000U;
    for (int i = 7; i < 15; ++i) w[i] = 0;
    w[15] = 24 * 8;

    for (int i = 16; i < 80; ++i)
        w[i] = rotl32(w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16], 1);

    uint32_t a = 0x67452301U, b = 0xEFCDAB89U, c = 0x98BADCFEU, d = 0x10325476U, e = 0xC3D2E1F0U;
    for (int i = 0; i < 80; ++i) {
        uint32_t f, k;
        if (i < 20)      { f = (b & c) | ((~b) & d); k = 0x5A827999U; }
        else if (i < 40) { f = b ^ c ^ d;            k = 0x6ED9EBA1U; }
        else if (i < 60) { f = (b & c) | (b & d) | (c & d); k = 0x8F1BBCDCU; }
        else             { f = b ^ c ^ d;            k = 0xCA62C1D6U; }
        uint32_t temp = rotl32(a, 5) + f + e + k + w[i];
        e = d; d = c; c = rotl32(b, 30); b = a; a = temp;
    }
    if (0x67452301U + a == target_h0) atomicAdd(hits, 1ULL);
}

int main() {
    constexpr uint64_t N = 1ULL << 28;  // 268,435,456 SHA-1 hashes
    unsigned long long *d_hits, h_hits = 0;
    cudaMalloc(&d_hits, sizeof(unsigned long long));
    cudaMemset(d_hits, 0, sizeof(unsigned long long));

    cudaDeviceSynchronize();
    auto t0 = std::chrono::high_resolution_clock::now();
    sha1_bench_kernel<<<(N + 255) / 256, 256>>>(0ULL, 0xc49d3608U, d_hits, N);
    cudaDeviceSynchronize();
    double sec = std::chrono::duration<double>(std::chrono::high_resolution_clock::now() - t0).count();

    cudaMemcpy(&h_hits, d_hits, sizeof(unsigned long long), cudaMemcpyDeviceToHost);
    std::cout << "CUDA SHA-1 Preimage Bench (RTX 5060 Ti): " << N << " hashes in " << sec
              << " s (" << (N / sec / 1e9) << " GH/s), 32-bit hits=" << h_hits << "\n";
    cudaFree(d_hits);
    return 0;
}
