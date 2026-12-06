CudaBuffer usage and host contract checks
=========================================

Purpose and ownership
---------------------
CudaBuffer<T> owns one contiguous CUDA device allocation. It is intended for
spatial double buffers and compatible spectral coefficient types. T must be
trivially copyable and must not be const or volatile. The default type is double.
Raw storage is allocated; element constructors are not invoked.

Copy construction/assignment are disabled because two owners must not free the
same allocation. Move construction/assignment transfer ownership and leave the
source empty and reusable. The destructor releases owned storage automatically.
Keep a buffer outside a repeated transform call if its allocation should survive
between calls; constructing a local buffer on every call still allocates each time.

Header-only implementation
--------------------------
Include <sweet/Memory/CudaBuffer.hpp>. Template definitions must be visible when
the compiler instantiates an element type, such as double or std::complex<double>.
Keeping definitions in the header supports these types without a separate .cu
file. A separate implementation file would require explicit instantiations for
the supported types or another arrangement that exposes the definitions.

The class contains host-side CUDA runtime calls, not device kernels. A consuming
GPU target needs CUDA headers and runtime linkage (for example CUDA::cudart in
CMake). Header-only does not eliminate the CUDA dependency. Consumers should
include this header only in their CUDA-enabled build paths.

Basic transfers
---------------
    #include <sweet/Memory/CudaBuffer.hpp>
    #include <complex>
    #include <utility>

    double input[] = {1.0, 2.0, 3.0, 4.0};
    double output[4] = {};
    CudaBuffer<double> grid(4);
    grid.upload(input);
    // Use grid.getData() as a device pointer with a compatible CUDA operation.
    grid.download(output);

    std::complex<double> coefficients[] = {{0.3, -0.2}, {7.0, 11.0}};
    CudaBuffer<std::complex<double>> spectral(2);
    spectral.upload(coefficients);

Use the exact coefficient type required by the consuming transformation API;
trivial copyability alone does not establish compatibility with another ABI.

Partial transfers
-----------------
    double replacement[] = {8.0, 9.0};
    grid.upload(replacement, 2, 1);  // Replace device elements 1 and 2.
    double middle[2] = {};
    grid.download(middle, 2, 1);     // Read device elements 1 and 2.

Counts and offsets are in elements, not bytes. The offset applies to the device
buffer; the host pointer starts at the first element being transferred. Callers
must provide host arrays large enough for count elements. A transfer must fit
the logical size, even if the allocation has extra capacity. A valid zero-length
transfer accepts nullptr and performs no CUDA call.

Size, capacity, and reuse
-------------------------
getSize() is the logical number of elements. getCapacity() is the allocated
number of elements. getBytes() is getSize()*sizeof(T), not the allocation size.

    grid.reserve(16);  // capacity=16; size remains 4; existing elements preserved.
    grid.resize(2);    // size=2; capacity stays 16; no allocation.
    grid.resize(4);    // size=4; capacity stays 16; initialize newly exposed data.
    grid.upload(input);
    grid.clear();      // size=0; capacity stays 16; no memory release.
    grid.resize(4);    // Reuse storage before uploading another field.

reserve() grows only when necessary and preserves existing logical elements.
resize() preserves the overlapping logical range; newly exposed elements have
unspecified contents and must be initialized before reading or transforming.
Neither operation zeroes storage. reserve() may copy data device-to-device;
reallocation invalidates pointers previously returned by getData().

Const access and moves
----------------------
    const CudaBuffer<double>& view = grid;
    const double* device_input = view.getData();
    view.download(output);
    const auto count = view.getSize();
    CudaBuffer<double> next(std::move(grid));

A trailing const qualifies the member function: it cannot change the object's
ordinary members and may be called through a const reference. For this API,
const access permits metadata reads and downloads but prevents upload, resizing,
and retrieval of a mutable pointer. It does not prevent another existing pointer
or device operation from changing the underlying allocation.
After the move above, next owns the allocation; grid is empty. Borrowed device
pointers are not owners: never free them or dereference them on the host.

Errors and cleanup
------------------
- CUDA allocation/copy/free failures reported by checked operations throw
  std::runtime_error with the operation name and CUDA error text.
- Element-to-byte overflow throws std::length_error before allocation.
- Invalid transfer ranges throw std::out_of_range.
- A null host pointer for a nonzero valid transfer throws std::invalid_argument.
- Allocation/copy failures during reserve() preserve the original allocation
  and metadata. CUDA context/device failures may require broader recovery.

release() frees storage and resets size/capacity on success. Use it when the
caller needs to observe cudaFree errors explicitly. Destructors and move
assignment do not throw; errors from their cleanup cudaFree calls are ignored.
Do not treat the absence of a destructor exception as proof of successful cleanup.

Device and stream requirements
------------------------------
Keep the same CUDA device current throughout the allocation's lifetime; the
class does not track devices or switch them automatically. Transfers use the
default stream. Explicitly synchronize producer/consumer work on other streams
before transfers, reallocation, release, or destruction. Do not access or modify
one buffer concurrently without external synchronization. This API has no
asynchronous transfer methods or stream parameters.

Host contract checks
--------------------
From the repository root:
    cmake -S tests/cuda_buffer -B tests/cuda_buffer/build
    cmake --build tests/cuda_buffer/build
    ctest --test-dir tests/cuda_buffer/build --output-on-failure

These checks use a local CUDA runtime mock, not an actual NVIDIA device.
They cover typed transfer byte counts, partial transfers, const access, range
and overflow rejection, capacity reuse, growth preservation, ownership moves,
allocation/copy failure rollback, and allocation cleanup.

Real CUDA compilation, device transfers and compute-sanitizer remain necessary
before integrating this buffer into the Sphere2D transformation paths.
