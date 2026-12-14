#include "test_environment.hpp"

namespace {
class MergeRegression : public sweet_tests::ParameterizedSphereFixture {
protected:
    void FillDenseSpectrum(DataSpectral &field, double scale) const {
        field.spectral_setZero();
        for (int n = 0; n < Modes(); ++n) {
            for (int m = 0; m <= n; ++m) {
                const double weight = scale / (1.0 + n * n);
                field.spectral_set(n, m,
                    {weight * std::cos(0.7 * n + 0.3 * m),
                     m == 0 ? 0.0 : weight * std::sin(0.2 * n - 0.9 * m)});
            }
        }
    }
};

TEST_P(MergeRegression, DenseSpectrumMatchesCpuAndPreservesInputs) {
    DataSpectral source(&config);
    FillDenseSpectrum(source, 1.0);
    const DataSpectral saved(source);
    const DataGrid reference = source.toGrid(false);
    const DataGrid saved_grid(reference);

    for (bool use_gpu : Selections()) {
        SCOPED_TRACE(::testing::Message() << "use_gpu=" << use_gpu);
        ASSERT_NO_FATAL_FAILURE(ExpectGridNear(reference, source.toGrid(use_gpu)));
        DataSpectral recovered(&config);
        recovered.spectral_setValue({91.0, -17.0});
        recovered.loadSphere2DDataGrid(reference, use_gpu);
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved, recovered));
        recovered.spectral_truncate(use_gpu);
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved, recovered));
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved, source, 0.0, 0.0));
        ASSERT_NO_FATAL_FAILURE(ExpectGridNear(saved_grid, reference, 0.0, 0.0));
    }
}

TEST_P(MergeRegression, MixedScalarAndVectorCallsReplacePreviousContents) {
    DataSpectral source(&config), recovered(&config);
    DataSpectral vrt(&config), div(&config), actual_vrt(&config), actual_div(&config);
    DataGrid scalar(&config, 77.0), u(&config, 88.0), v(&config, 99.0);

    // Include a zero field between nonzero fields to expose stale scratch data.
    for (double scale : {1.0, 0.0, -0.5, 2.0}) {
        SCOPED_TRACE(::testing::Message() << "scale=" << scale);
        FillDenseSpectrum(source, scale);
        const DataSpectral saved(source);
        const DataGrid reference = source.toGrid(false);
        operators.scalar_spectral_2_physical(source, scalar);
        ASSERT_NO_FATAL_FAILURE(ExpectGridNear(reference, scalar));

        vrt.spectral_setZero(); div.spectral_setZero();
        vrt.spectral_set(2, 1, {0.25 * scale, -0.1 * scale});
        div.spectral_set(3, 2, {-0.3 * scale, 0.05 * scale});
        const DataSpectral saved_vrt(vrt), saved_div(div);
        operators.vrtdiv_2_uv(vrt, div, u, v);
        const DataGrid saved_u(u), saved_v(v);
        operators.uv_2_vrtdiv(u, v, actual_vrt, actual_div);
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved_vrt, actual_vrt));
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved_div, actual_div));
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved_vrt, operators.uv_2_vort(u, v)));
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved_div, operators.uv_2_div(u, v)));
        ASSERT_NO_FATAL_FAILURE(ExpectGridNear(saved_u, u, 0.0, 0.0));
        ASSERT_NO_FATAL_FAILURE(ExpectGridNear(saved_v, v, 0.0, 0.0));
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved_vrt, vrt, 0.0, 0.0));
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved_div, div, 0.0, 0.0));

        // Read the scalar result after the vector calls, then reverse direction.
        operators.scalar_grid_2_spectral(scalar, recovered);
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved, recovered));
        ASSERT_NO_FATAL_FAILURE(ExpectGridNear(reference, source.toGrid()));
        ASSERT_NO_FATAL_FAILURE(ExpectGridNear(reference, operators.scalar_spectral_2_physical(source)));
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved, operators.scalar_grid_2_spectral(reference)));
        source.spectral_truncate();
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(saved, source));
    }
}

TEST_P(MergeRegression, VectorComponentsRemainIndependentAcrossCalls) {
    DataSpectral vrt(&config), div(&config), actual_vrt(&config), actual_div(&config);
    DataGrid u(&config), v(&config);
    // Test pure components and zero after both outputs have held nonzero data.
    for (int active : {3, 1, 2, 0, 3}) {
        SCOPED_TRACE(::testing::Message() << "active components=" << active);
        vrt.spectral_setZero(); div.spectral_setZero();
        if (active & 1) vrt.spectral_set(Modes() - 1, Modes() - 2, {0.25, -0.1});
        if (active & 2) div.spectral_set(Modes() - 2, Modes() - 3, {-0.3, 0.05});
        operators.vrtdiv_2_uv(vrt, div, u, v);
        operators.uv_2_vrtdiv(u, v, actual_vrt, actual_div);
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(vrt, actual_vrt));
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(div, actual_div));
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(vrt, operators.uv_2_vort(u, v)));
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(div, operators.uv_2_div(u, v)));
    }
}

INSTANTIATE_TEST_SUITE_P(Resolutions, MergeRegression, ::testing::Values(16, 32, 128));

using Config = sweet::Data::Sphere2D::Config;
using DataSpectral = sweet::Data::Sphere2D::DataSpectral;
using DataGrid = sweet::Data::Sphere2D::DataGrid;

void CheckIndependentContext(Config &config, double scale) {
    DataSpectral source(&config), recovered(&config);
    source.spectral_setZero();
    source.spectral_set(2, 1, {0.3 * scale, -0.2 * scale});
    source.spectral_set(config.spectral_modes_n_max, config.spectral_modes_m_max,
                        {-0.1 * scale, 0.05 * scale});
    const DataSpectral saved(source);
    const DataGrid reference = source.toGrid(false);
    const DataGrid actual = source.toGrid();
    recovered.loadSphere2DDataGrid(actual);
    for (int i = 0; i < config.spectral_array_data_number_of_elements; ++i) {
        SCOPED_TRACE(::testing::Message() << "spectral index=" << i);
        const auto expected = saved.spectral_space_data[i];
        ASSERT_TRUE(std::isfinite(recovered.spectral_space_data[i].real()));
        ASSERT_TRUE(std::isfinite(recovered.spectral_space_data[i].imag()));
        EXPECT_LE(std::abs(recovered.spectral_space_data[i] - expected),
                  1e-11 + 1e-10 * std::abs(expected));
        EXPECT_EQ(source.spectral_space_data[i], expected);
    }
    for (int j = 0; j < config.grid_num_lat; ++j) {
        for (int i = 0; i < config.grid_num_lon; ++i) {
#if SPHERE2D_DATA_GRID_LAYOUT == SPHERE2D_DATA_LAT_CONTIGUOUS
            const auto index = static_cast<std::size_t>(i) * config.grid_num_lat + j;
#else
            const auto index = static_cast<std::size_t>(j) * config.grid_num_lon + i;
#endif
            const double expected = reference.grid_space_data[index];
            ASSERT_TRUE(std::isfinite(actual.grid_space_data[index]));
            EXPECT_LE(std::abs(actual.grid_space_data[index] - expected),
                      1e-11 + 1e-10 * std::abs(expected));
        }
    }
}

TEST(MergeConfigurations, AlternatingSmallAndLargePlansRemainIndependent) {
    Config small, large;
    ASSERT_TRUE(small.setup(48, 24, 16, 16, sweet::Tools::TransformationPlans::QUICK, 0, 1));
    ASSERT_TRUE(large.setup(384, 192, 128, 128, sweet::Tools::TransformationPlans::QUICK, 0, 1));
    for (double scale : {1.0, 0.0, -2.0}) {
        ASSERT_NO_FATAL_FAILURE(CheckIndependentContext(small, scale));
        ASSERT_NO_FATAL_FAILURE(CheckIndependentContext(large, -scale));
        ASSERT_NO_FATAL_FAILURE(CheckIndependentContext(small, 0.5 * scale));
    }
}

TEST(MergeConfigurations, DestroyingAnotherPlanDoesNotInvalidateLivePlan) {
    Config survivor;
    ASSERT_TRUE(survivor.setup(96, 48, 32, 32, sweet::Tools::TransformationPlans::QUICK, 0, 1));
    ASSERT_NO_FATAL_FAILURE(CheckIndependentContext(survivor, 1.0));
    for (int modes : {16, 128, 16}) {
        {
            Config temporary;
            ASSERT_TRUE(temporary.setup(3 * modes, 3 * modes / 2, modes, modes,
                sweet::Tools::TransformationPlans::QUICK, 0, 1));
            ASSERT_NO_FATAL_FAILURE(CheckIndependentContext(temporary, -0.5));
        }
        ASSERT_NO_FATAL_FAILURE(CheckIndependentContext(survivor, -2.0));
    }
}
} // namespace
