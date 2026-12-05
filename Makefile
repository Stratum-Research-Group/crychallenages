CXX = g++
CXXFLAGS = -O3 -march=native -std=c++20 -fopenmp
NVCC = /opt/cuda/bin/nvcc

.PHONY: all cuda test clean

all: crypto_kernels libcrypto_kernels.so

crypto_kernels: crypto_kernels.cpp
	$(CXX) $(CXXFLAGS) $< -o $@

libcrypto_kernels.so: crypto_kernels.cpp
	$(CXX) $(CXXFLAGS) -shared -fPIC $< -o $@

cuda: batch_modexp.cu
	$(NVCC) -O3 $< -o batch_modexp

test: all
	./crypto_kernels
	python3 kernels_ctypes.py
	python3 -c "import tests.test_all as t; [getattr(t, n)() for n in dir(t) if n.startswith('test_') and 'hnp' not in n]"

full: test
	python3 p384_hnp_challenge.py

clean:
	rm -f crypto_kernels libcrypto_kernels.so batch_modexp
