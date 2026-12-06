#include "test_environment.hpp"

namespace {
class Backend : public sweet_tests::SphereFixture {};

TEST_F(Backend, DefaultAgreesWithExplicitSelection) {
    DataGrid expected(&config);
    FillAnalyticalField(expected);
    DataSpectral explicit_result(&config), default_result(&config);
    explicit_result.spectral_setZero();
    default_result.spectral_setZero();
    explicit_result.loadSphere2DDataGrid(expected, kDefaultGpu);
    default_result.loadSphere2DDataGrid(expected);
    ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(explicit_result, default_result));
    ASSERT_NO_FATAL_FAILURE(ExpectGridNear(expected, default_result.toGrid()));
    ASSERT_NO_FATAL_FAILURE(ExpectGridNear(expected, default_result.getSphere2DDataGrid()));
    ASSERT_NO_FATAL_FAILURE(ExpectGridNear(explicit_result.toGrid(kDefaultGpu), default_result.toGrid()));
}

TEST_F(Backend, ExplicitCpuWorksInCudaBuild) {
#if SWEET_USE_SPHERE2D_GPU
    DataGrid expected(&config, 2.0);
    DataSpectral actual(&config);
    actual.spectral_setZero();
    actual.loadSphere2DDataGrid(expected, false);
    EXPECT_NEAR(actual.spectral_get_(0, 0).real(),
                2.0 * std::sqrt(4.0 * std::acos(-1.0)), kAbsoluteTolerance);
    ASSERT_NO_FATAL_FAILURE(ExpectGridNear(expected, actual.toGrid(false)));
#else
    GTEST_SKIP() << "This case verifies explicit CPU selection inside a CUDA build.";
#endif
}

TEST_F(Backend, ExplicitGpuRejectedInCpuBuild) {
#if !SWEET_USE_SPHERE2D_GPU
    ::testing::GTEST_FLAG(death_test_style) = "threadsafe";
    DataGrid grid(&config, 1.0);
    DataSpectral spectral(&config);
    spectral.spectral_setZero();
    const char *message = "Sphere2D GPU transforms are disabled";
    EXPECT_DEATH(spectral.loadSphere2DDataGrid(grid, true), message);
    EXPECT_DEATH(spectral.toGrid(true), message);
    EXPECT_DEATH(spectral.getSphere2DDataGrid(true), message);
    EXPECT_DEATH(spectral.getSphere2DDataGridComplex(true), message);
    EXPECT_DEATH(spectral.spectral_truncate(true), message);
#else
    GTEST_SKIP() << "GPU requests are supported in a CUDA build.";
#endif
}
} // namespace
