#include <chrono>
#include <cstdint>
#include <cuda_runtime.h>
#include <iostream>
#include <vector>

__device__ __forceinline__ uint64_t mul_mod64(uint64_t a, uint64_t b, uint64_t mod) {
    return static_cast<uint64_t>((static_cast<unsigned __int128>(a) * b) % mod);
}

__device__ __forceinline__ uint64_t gcd64(uint64_t a, uint64_t b) {
    while (b) { uint64_t t = a % b; a = b; b = t; }
    return a;
}

// 1. Batch Constant-Time ModExp Kernel
__global__ void turbo_batch_modexp(const uint64_t* bases, uint64_t exp, uint64_t mod, uint64_t* out, int n) {
    int idx = blockIdx.x * blockDim.x + threadIdx.x;
    if (idx >= n) return;
    uint64_t r0 = 1, r1 = bases[idx] % mod;
    for (int i = 63; i >= 0; --i) {
        uint64_t mask = -((exp >> i) & 1ULL);
        uint64_t t = mask & (r0 ^ r1);
        r0 ^= t; r1 ^= t;
        r1 = mul_mod64(r0, r1, mod);
        r0 = mul_mod64(r0, r0, mod);
        t = mask & (r0 ^ r1);
        r0 ^= t; r1 ^= t;
    }
    out[idx] = r0;
}

// 2. Parallel Pollard's Rho Kernel (65,536 independent walks on N)
__global__ void turbo_pollard_rho(uint64_t N, unsigned long long* found_factor, int max_steps) {
    int idx = blockIdx.x * blockDim.x + threadIdx.x;
    uint64_t x = 2ULL + idx;
    uint64_t y = x;
    uint64_t c = 1ULL + (idx & 255);
    for (int step = 0; step < max_steps; ++step) {
        if (*found_factor != 0) return;
        x = (mul_mod64(x, x, N) + c) % N;
        y = (mul_mod64(y, y, N) + c) % N;
        y = (mul_mod64(y, y, N) + c) % N;
        uint64_t diff = (x > y) ? (x - y) : (y - x);
        uint64_t g = gcd64(diff, N);
        if (g > 1 && g < N) {
            atomicCAS(found_factor, 0ULL, static_cast<unsigned long long>(g));
            return;
        }
    }
}

int main() {
    // 1. Batch ModExp (1M ops)
    constexpr int N_MOD = 1 << 20;
    std::vector<uint64_t> h_b(N_MOD);
    for (int i = 0; i < N_MOD; ++i) h_b[i] = 0x123456789ABCDEF0ULL + i;
    uint64_t *d_b, *d_o;
    cudaMalloc(&d_b, N_MOD * sizeof(uint64_t));
    cudaMalloc(&d_o, N_MOD * sizeof(uint64_t));
    cudaMemcpy(d_b, h_b.data(), N_MOD * sizeof(uint64_t), cudaMemcpyHostToDevice);

    cudaDeviceSynchronize();
    auto t0 = std::chrono::high_resolution_clock::now();
    turbo_batch_modexp<<<(N_MOD + 255) / 256, 256>>>(d_b, 65537ULL, 0xFFFFFFFFFFFFFFC5ULL, d_o, N_MOD);
    cudaDeviceSynchronize();
    double ms_mod = std::chrono::duration<double, std::milli>(std::chrono::high_resolution_clock::now() - t0).count();
    std::cout << "CryMeARiver Turbo ModExp (RTX 5060 Ti): " << N_MOD << " x 64-bit CT modexp in " << ms_mod << " ms\n";
    cudaFree(d_b); cudaFree(d_o);

    // 2. Parallel Pollard's Rho on 60-bit semiprime N = 1073741789 * 1073741827
    uint64_t N = 1152921470247108503ULL;
    unsigned long long *d_fac, h_fac = 0;
    cudaMalloc(&d_fac, sizeof(unsigned long long));
    cudaMemset(d_fac, 0, sizeof(unsigned long long));

    cudaDeviceSynchronize();
    auto t1 = std::chrono::high_resolution_clock::now();
    turbo_pollard_rho<<<256, 256>>>(N, d_fac, 4096);
    cudaDeviceSynchronize();
    double ms_rho = std::chrono::duration<double, std::milli>(std::chrono::high_resolution_clock::now() - t1).count();
    cudaMemcpy(&h_fac, d_fac, sizeof(unsigned long long), cudaMemcpyDeviceToHost);
    std::cout << "CryMeARiver Turbo Pollard-Rho (60-bit N): factor=" << h_fac << " in " << ms_rho << " ms\n";
    cudaFree(d_fac);
    return 0;
}
