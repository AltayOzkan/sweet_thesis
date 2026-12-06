#include "CudaBuffer.hpp"
#include <cuda_runtime.h>


CudaBuffer::CudaBuffer(size_t n){
    this->size = n;
    cudaMalloc(&d_data, sizeof(double) * size);
}

CudaBuffer::~CudaBuffer(){
    cudaFree(d_data);
}

void CudaBuffer::upload(const double* host_data){
    cudaMemcpy(d_data,host_data,size,cudaMemcpyHostToDevice);
}




void CudaBuffer::download(double* host_data){
    cudaMemcpy(host_data,d_data,size,cudaMemcpyDeviceToHost);
}


double* CudaBuffer::getData(){
    return d_data;
}

size_t CudaBuffer::getSize(){
    return size;
}