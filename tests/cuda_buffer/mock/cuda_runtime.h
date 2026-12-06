#pragma once
#include <cstddef>
#include <cstdlib>
#include <cstring>
#include <unordered_map>
using cudaError_t = int;
inline constexpr cudaError_t cudaSuccess = 0;
enum cudaMemcpyKind { cudaMemcpyHostToDevice, cudaMemcpyDeviceToHost, cudaMemcpyDeviceToDevice };
namespace mock_cuda {
inline std::unordered_map<void*, std::size_t> allocations;
inline bool failAllocation = false, failCopy = false;
inline int allocationCalls = 0;
}
inline const char* cudaGetErrorString(cudaError_t) { return "injected CUDA error"; }
inline cudaError_t cudaMalloc(void** pointer, std::size_t bytes) {
    ++mock_cuda::allocationCalls;
    if (mock_cuda::failAllocation) return 1;
    *pointer = std::malloc(bytes);
    if (!*pointer) return 1;
    mock_cuda::allocations[*pointer] = bytes;
    return cudaSuccess;
}
inline cudaError_t cudaFree(void* pointer) {
    if (!pointer) return cudaSuccess;
    if (mock_cuda::allocations.erase(pointer) != 1) std::abort();
    std::free(pointer);
    return cudaSuccess;
}
inline cudaError_t cudaMemcpy(void* dst, const void* src, std::size_t bytes, cudaMemcpyKind) {
    if (mock_cuda::failCopy) return 1;
    std::memcpy(dst, src, bytes);
    return cudaSuccess;
}
