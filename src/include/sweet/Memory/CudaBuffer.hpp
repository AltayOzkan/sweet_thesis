#pragma once

#include <cuda_runtime.h>
#include <cstddef>
#include <limits>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <utility>

/**
 * Owns a contiguous allocation of T elements in CUDA device memory.
 *
 * 
 * T must be an unqualified, trivially copyable type. Sizes and offsets are
 * measured in elements; CUDA calls receive the corresponding byte count.
 * The allocation contains raw storage: element constructors are not called.
 *
 * Ownership is exclusive and transferable through move operations. Keep the
 * allocation's CUDA device current throughout its lifetime. Transfers use the
 * default stream; synchronize work on other streams before access, resizing,
 * release, or destruction. Access to one buffer is not internally synchronized.
 *
 * Template definitions remain in this header so each translation unit can
 * instantiate its element type. Consumers need CUDA headers and runtime linkage,
 * but no separate CudaBuffer .cu translation unit.
 */
template <typename T = double>
class CudaBuffer {
    static_assert(std::is_trivially_copyable<T>::value,
                  "CudaBuffer requires a trivially copyable element type");
    static_assert(!std::is_const<T>::value && !std::is_volatile<T>::value,
                  "CudaBuffer requires an unqualified element type");

    T* d_data = nullptr;
    std::size_t size = 0;
    std::size_t capacity = 0;

    static std::size_t bytes(std::size_t count) {
        if (count > std::numeric_limits<std::size_t>::max() / sizeof(T))
            throw std::length_error("CudaBuffer byte count overflow");
        return count * sizeof(T);
    }

    static void check(cudaError_t result, const char* operation) {
        if (result != cudaSuccess)
            throw std::runtime_error(std::string(operation) + ": " + cudaGetErrorString(result));
    }

    void checkRange(std::size_t count, std::size_t offset) const {
        if (offset > size || count > size - offset)
            throw std::out_of_range("CudaBuffer transfer exceeds logical size");
    }

public:
    /// Construct an empty buffer without allocating device memory.
    CudaBuffer() noexcept = default;

    /// Allocate count elements with unspecified initial contents.
    /// A zero count performs no CUDA call. Allocation failures throw runtime_error;
    /// a byte-count overflow throws length_error.
    explicit CudaBuffer(std::size_t count) {
        if (count == 0)
            return;
        void* allocation = nullptr;
        check(cudaMalloc(&allocation, bytes(count)), "cudaMalloc");
        d_data = static_cast<T*>(allocation);
        size = capacity = count;
    }

    // Cleanup cannot throw during stack unwinding. Use release() when the
    // caller needs to observe a cudaFree error explicitly.
    ~CudaBuffer() noexcept {
        if (d_data)
            (void)cudaFree(d_data);
    }

    CudaBuffer(const CudaBuffer&) = delete;
    CudaBuffer& operator=(const CudaBuffer&) = delete;

    /// Transfer ownership; the source becomes empty and remains reusable.
    CudaBuffer(CudaBuffer&& other) noexcept { swap(other); }

    /// Replace this allocation with the source allocation. Existing storage is
    /// released without throwing; self-move leaves the buffer unchanged.
    CudaBuffer& operator=(CudaBuffer&& other) noexcept {
        if (this != &other) {
            CudaBuffer replacement(std::move(other));
            swap(replacement);
        }
        return *this;
    }

    /// Exchange allocation ownership and metadata without copying device data.
    void swap(CudaBuffer& other) noexcept {
        using std::swap;
        swap(d_data, other.d_data);
        swap(size, other.size);
        swap(capacity, other.capacity);
    }

    /// Ensure capacity >= count without changing the logical size.
    /// Existing logical contents are preserved by a device-to-device copy.
    /// No allocation occurs when capacity is sufficient. Growth invalidates
    /// previously obtained pointers. New storage is uninitialized.
    /// Allocation/copy failures leave the original allocation and metadata intact.
    void reserve(std::size_t count) {
        if (count <= capacity)
            return;
        CudaBuffer replacement(count);
        if (size != 0)
            check(cudaMemcpy(replacement.d_data, d_data, bytes(size),
                             cudaMemcpyDeviceToDevice), "cudaMemcpy(device-to-device)");
        replacement.size = size;
        swap(replacement);
    }

    // Shrinking retains capacity. Growing preserves existing logical elements
    // but does not initialize the new range. A reallocation invalidates pointers.
    void resize(std::size_t count) {
        reserve(count);
        size = count;
    }

    /// Set logical size to zero without freeing storage or overwriting bytes.
    /// A later resize can reuse the retained capacity.
    void clear() noexcept { size = 0; }

    /// Free device storage and reset size/capacity to zero on success.
    /// Unlike destructor cleanup, cudaFree failures are reported as runtime_error.
    void release() {
        if (d_data)
            check(cudaFree(d_data), "cudaFree");
        d_data = nullptr;
        size = capacity = 0;
    }

    /// Copy getSize() elements from host memory; the source must be large enough.
    void upload(const T* host_data) { upload(host_data, size); }

    /// Copy count elements from host_data to device indices [offset, offset+count).
    /// offset applies to the device buffer, not the host pointer. The range must
    /// fit the logical size, not merely the capacity. A valid zero-length transfer
    /// is a no-op and accepts nullptr. Nonzero transfers require a valid pointer.
    /// Throws out_of_range, invalid_argument, or runtime_error on failure.
    void upload(const T* host_data, std::size_t count, std::size_t offset = 0) {
        checkRange(count, offset);
        if (count == 0)
            return;
        if (!host_data)
            throw std::invalid_argument("CudaBuffer upload source is null");
        check(cudaMemcpy(d_data + offset, host_data, bytes(count),
                         cudaMemcpyHostToDevice), "cudaMemcpy(host-to-device)");
    }

    /// Copy getSize() elements to host memory without modifying this buffer.
    void download(T* host_data) const { download(host_data, size); }

    /// Copy device indices [offset, offset+count) to count host elements.
    /// Range, null-pointer, and error rules match upload(). The caller owns and
    /// sizes the host destination; its extent cannot be inferred from a pointer.
    void download(T* host_data, std::size_t count, std::size_t offset = 0) const {
        checkRange(count, offset);
        if (count == 0)
            return;
        if (!host_data)
            throw std::invalid_argument("CudaBuffer download destination is null");
        check(cudaMemcpy(host_data, d_data + offset, bytes(count),
                         cudaMemcpyDeviceToHost), "cudaMemcpy(device-to-host)");
    }

    /// Borrow the device pointer. Do not dereference it on the host or free it.
    /// Reallocation/release invalidates it; moves transfer its owner.
    T* getData() noexcept { return d_data; }
    /// A const buffer exposes a pointer that cannot modify elements through it.
    const T* getData() const noexcept { return d_data; }
    /// Number of logical elements accessible to transfers.
    std::size_t getSize() const noexcept { return size; }
    /// Allocated element capacity; may exceed the logical size after shrinking.
    std::size_t getCapacity() const noexcept { return capacity; }
    /// Logical byte count (size * sizeof(T)), excluding unused capacity.
    std::size_t getBytes() const noexcept { return size * sizeof(T); }
};
