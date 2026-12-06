#include <gtest/gtest.h>
#include <complex>
#if SWEET_USE_SPHERE2D_GPU
#include <sweet/Memory/CudaBuffer.hpp>
#include <array>
#include <utility>

TEST(CudaBufferDevice, TypedTransfersSurviveReserveAndMove) {
    using Value = std::complex<double>;
    const std::array<Value, 3> expected{{{0.3, -0.2}, {7.0, 11.0}, {-2.5, 0.125}}};
    std::array<Value, 3> actual{};
    CudaBuffer<Value> source(expected.size());
    source.upload(expected.data());
    source.reserve(17);
    EXPECT_EQ(source.getSize(), expected.size());
    EXPECT_GE(source.getCapacity(), 17u);
    CudaBuffer<Value> moved(std::move(source));
    EXPECT_EQ(source.getData(), nullptr);
    EXPECT_EQ(source.getSize(), 0u);
    moved.download(actual.data());
    EXPECT_EQ(actual, expected);
    moved.release();
    EXPECT_EQ(moved.getData(), nullptr);
    EXPECT_EQ(moved.getCapacity(), 0u);
}

TEST(CudaBufferDevice, PartialTransfersAndResizePreserveLogicalRange) {
    const std::array<double, 5> input{{1.25, -2.5, 3.75, 4.125, -5.5}};
    std::array<double, 5> output{};
    CudaBuffer<double> buffer(input.size());
    buffer.upload(input.data());
    const double patch[] = {8.5, -9.25};
    buffer.upload(patch, 2, 1);
    buffer.download(output.data());
    const std::array<double, 5> expected{{1.25, 8.5, -9.25, 4.125, -5.5}};
    EXPECT_EQ(output, expected);
    buffer.resize(3);
    std::array<double, 3> prefix{};
    buffer.download(prefix.data());
    EXPECT_EQ(prefix[0], expected[0]);
    EXPECT_EQ(prefix[1], expected[1]);
    EXPECT_EQ(prefix[2], expected[2]);
    EXPECT_THROW(buffer.download(output.data(), 4), std::out_of_range);
    EXPECT_THROW(buffer.upload(nullptr, 1), std::invalid_argument);
}
#endif
