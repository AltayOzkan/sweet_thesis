#pragma once

#include <cuda_runtime.h>
#include <cstddef>

class CudaBuffer {
private:
    double* d_data = nullptr;
    size_t size;

public:
    // Constructor
    explicit CudaBuffer(size_t n);

    // Destructor
    ~CudaBuffer();

    // Memory transfer
    void upload(const double* h_data);
    void download(double* h_data);

    // Getters
    double* getData();
    size_t getSize() const;

    // Disable copying
    CudaBuffer(const CudaBuffer&) = delete;
    CudaBuffer& operator=(const CudaBuffer&) = delete;
};