#include "test_environment.hpp"

namespace {
class Spectral : public sweet_tests::ParameterizedSphereFixture {};

TEST_P(Spectral, ZeroFieldAnalysisIsZero) {
    DataGrid zero(&config, 0.0);
    DataSpectral expected(&config);
    expected.spectral_setZero();
    for (bool use_gpu : Selections()) {
        SCOPED_TRACE(::testing::Message() << "use_gpu=" << use_gpu);
        DataSpectral actual(&config);
        actual.spectral_setValue({7.0, 0.0});
        actual.loadSphere2DDataGrid(zero, use_gpu);
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(expected, actual));
        ASSERT_NO_FATAL_FAILURE(ExpectGridNear(zero, actual.toGrid(use_gpu)));
    }
    const DataSpectral default_result(zero);
    ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(expected, default_result));
}

TEST_P(Spectral, ConstantFieldRoundTrip) {
    DataGrid field(&config, 2.0);
    DataSpectral expected(&config);
    expected.spectral_setZero();
    // Orthonormal Y_0^0 = 1/sqrt(4*pi), with SHT_NO_CS_PHASE.
    expected.spectral_set(0, 0, {2.0 * std::sqrt(4.0 * std::acos(-1.0)), 0.0});
    for (bool use_gpu : Selections()) {
        SCOPED_TRACE(::testing::Message() << "use_gpu=" << use_gpu);
        DataSpectral actual(&config);
        actual.spectral_setZero();
        actual.loadSphere2DDataGrid(field, use_gpu);
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(expected, actual));
        ASSERT_NO_FATAL_FAILURE(ExpectGridNear(field, actual.toGrid(use_gpu)));
    }
}

TEST_P(Spectral, SingleHarmonicCpuGpuAgreement) {
    for (const int degree : {2, Modes() - 1}) {
        for (const int order : {0, degree - 1, degree}) {
            SCOPED_TRACE(::testing::Message() << "degree=" << degree << ", order=" << order);
            DataSpectral expected(&config);
            expected.spectral_setZero();
            expected.spectral_set(degree, order, {0.3, order == 0 ? 0.0 : 0.1});
            const DataGrid reference = expected.toGrid(false);
            for (bool use_gpu : Selections()) {
                SCOPED_TRACE(::testing::Message() << "use_gpu=" << use_gpu);
                const DataGrid grid = expected.toGrid(use_gpu);
                ASSERT_NO_FATAL_FAILURE(ExpectGridNear(reference, grid));
                DataSpectral recovered(&config);
                recovered.spectral_setZero();
                recovered.loadSphere2DDataGrid(grid, use_gpu);
                ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(expected, recovered));
            }
        }
    }
}

TEST_P(Spectral, ComplexGridMatchesRealGrid) {
    DataGrid expected(&config);
    FillAnalyticalField(expected);
    DataSpectral spectral(expected);
    auto check = [&](const sweet::Data::Sphere2DComplex::DataGrid &actual) {
        for (int j = 0; j < config.grid_num_lat; ++j) {
            for (int i = 0; i < config.grid_num_lon; ++i) {
                SCOPED_TRACE(::testing::Message() << "longitude=" << i << ", latitude=" << j);
                const auto index = Index(i, j);
                const auto value = actual.grid_space_data[index];
                ASSERT_TRUE(std::isfinite(value.real()) && std::isfinite(value.imag()));
                EXPECT_NEAR(value.real(), expected.grid_space_data[index],
                            kAbsoluteTolerance + kRelativeTolerance * std::abs(expected.grid_space_data[index]));
                EXPECT_NEAR(value.imag(), 0.0, kAbsoluteTolerance);
            }
        }
    };
    for (bool use_gpu : Selections()) {
        SCOPED_TRACE(::testing::Message() << "use_gpu=" << use_gpu);
        ASSERT_NO_FATAL_FAILURE(check(spectral.getSphere2DDataGridComplex(use_gpu)));
    }
    ASSERT_NO_FATAL_FAILURE(check(spectral.getSphere2DDataGridComplex()));
}

TEST_P(Spectral, AnalysisPreservesInputGrid) {
    DataGrid source(&config);
    FillAnalyticalField(source);
    const DataGrid saved(source);
    DataSpectral result(&config);
    result.spectral_setZero();
    result.loadSphere2DDataGrid(source);
    ASSERT_NO_FATAL_FAILURE(ExpectGridNear(saved, source, 0.0, 0.0));
    ASSERT_NO_FATAL_FAILURE(ExpectGridNear(saved, result.toGrid()));
    for (bool use_gpu : Selections()) {
        SCOPED_TRACE(::testing::Message() << "use_gpu=" << use_gpu);
        result.loadSphere2DDataGrid(source, use_gpu);
        ASSERT_NO_FATAL_FAILURE(ExpectGridNear(saved, source, 0.0, 0.0));
        ASSERT_NO_FATAL_FAILURE(ExpectGridNear(saved, result.toGrid(use_gpu)));
    }
}

TEST_P(Spectral, SynthesisPreservesInputCoefficients) {
    DataSpectral source(&config);
    FillSpectral(source);
    const DataSpectral saved(source);
    source.toGrid();
    ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved, source, 0.0, 0.0));
    source.getSphere2DDataGrid();
    ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved, source, 0.0, 0.0));
    source.getSphere2DDataGridComplex();
    ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved, source, 0.0, 0.0));
    for (bool use_gpu : Selections()) {
        SCOPED_TRACE(::testing::Message() << "use_gpu=" << use_gpu);
        source.toGrid(use_gpu);
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved, source, 0.0, 0.0));
        source.getSphere2DDataGrid(use_gpu);
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved, source, 0.0, 0.0));
        source.getSphere2DDataGridComplex(use_gpu);
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved, source, 0.0, 0.0));
    }
}

TEST_P(Spectral, TruncationCpuGpuAgreement) {
    DataSpectral expected(&config);
    FillSpectral(expected);
    for (bool use_gpu : Selections()) {
        SCOPED_TRACE(::testing::Message() << "use_gpu=" << use_gpu);
        DataSpectral actual(expected);
        actual.spectral_truncate(use_gpu);
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(expected, actual));
    }
    DataSpectral default_result(expected);
    default_result.spectral_truncate();
    ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(expected, default_result));
}

INSTANTIATE_TEST_SUITE_P(Resolutions, Spectral, ::testing::Values(16, 32));
} // namespace
