#include <chrono>
#include <cstdint>
#include <cuda_runtime.h>
#include <iostream>
#include <vector>

// CUDA Batch 64-bit Constant-Time Modular Exponentiation Kernel
extern "C" __global__ void batch_pow_mod64_ct(const uint64_t* bases, const uint64_t* exps,
                                              const uint64_t* mods, uint64_t* out, int n) {
    int idx = blockIdx.x * blockDim.x + threadIdx.x;
    if (idx >= n) return;
    uint64_t base = bases[idx];
    uint64_t exp = exps[idx];
    uint64_t mod = mods[idx];
    uint64_t r0 = 1, r1 = base % mod;
    for (int i = 63; i >= 0; --i) {
        uint64_t bit = (exp >> i) & 1ULL;
        uint64_t mask = -bit;
        uint64_t t = mask & (r0 ^ r1);
        r0 ^= t; r1 ^= t;
        r1 = static_cast<uint64_t>((static_cast<unsigned __int128>(r0) * r1) % mod);
        r0 = static_cast<uint64_t>((static_cast<unsigned __int128>(r0) * r0) % mod);
        t = mask & (r0 ^ r1);
        r0 ^= t; r1 ^= t;
    }
    out[idx] = r0;
}

int main() {
    constexpr int N = 1 << 20;  // 1,048,576 parallel modexps
    std::vector<uint64_t> h_b(N), h_e(N, 65537ULL), h_m(N, 0xFFFFFFFFFFFFFFC5ULL), h_o(N);
    for (int i = 0; i < N; ++i) h_b[i] = 0x123456789ABCDEF0ULL + i;

    uint64_t *d_b, *d_e, *d_m, *d_o;
    cudaMalloc(&d_b, N * sizeof(uint64_t));
    cudaMalloc(&d_e, N * sizeof(uint64_t));
    cudaMalloc(&d_m, N * sizeof(uint64_t));
    cudaMalloc(&d_o, N * sizeof(uint64_t));
    cudaMemcpy(d_b, h_b.data(), N * sizeof(uint64_t), cudaMemcpyHostToDevice);
    cudaMemcpy(d_e, h_e.data(), N * sizeof(uint64_t), cudaMemcpyHostToDevice);
    cudaMemcpy(d_m, h_m.data(), N * sizeof(uint64_t), cudaMemcpyHostToDevice);

    cudaDeviceSynchronize();
    auto t0 = std::chrono::high_resolution_clock::now();
    batch_pow_mod64_ct<<<(N + 255) / 256, 256>>>(d_b, d_e, d_m, d_o, N);
    cudaDeviceSynchronize();
    double ms = std::chrono::duration<double, std::milli>(std::chrono::high_resolution_clock::now() - t0).count();

    cudaMemcpy(h_o.data(), d_o, N * sizeof(uint64_t), cudaMemcpyDeviceToHost);
    std::cout << "CUDA Batch ModExp: " << N << " x 64-bit CT modexp in " << ms
              << " ms (out[0]=" << h_o[0] << ")\n";

    cudaFree(d_b); cudaFree(d_e); cudaFree(d_m); cudaFree(d_o);
    return 0;
}
