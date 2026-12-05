#include <cstdint>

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
