#include "test_environment.hpp"

namespace {
class Lifecycle : public sweet_tests::ParameterizedSphereFixture {};

TEST_P(Lifecycle, RepeatedTransformsRemainCorrect) {
    DataSpectral initial(&config);
    FillSpectral(initial);
    DataSpectral current(initial);
    for (int iteration = 0; iteration < 100; ++iteration) {
        SCOPED_TRACE(::testing::Message() << "iteration=" << iteration);
        const DataGrid grid = current.toGrid();
        ASSERT_NO_FATAL_FAILURE(ExpectFiniteGrid(grid));
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(initial, current));
        current.loadSphere2DDataGrid(grid);
        ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(initial, current));
    }
}

TEST_P(Lifecycle, RepeatedConfigSetupAndCleanup) {
    for (int iteration = 0; iteration < 10; ++iteration) {
        SCOPED_TRACE(::testing::Message() << "iteration=" << iteration);
        Config local;
        ASSERT_TRUE(local.setup(3 * Modes(), 3 * Modes() / 2, Modes(), Modes(),
            sweet::Tools::TransformationPlans::QUICK, 0, 1));
        {
            DataGrid expected(&local);
            FillAnalyticalField(expected);
            const DataSpectral spectral(expected);
            const DataGrid actual = spectral.toGrid();
            ASSERT_NO_FATAL_FAILURE(ExpectGridNear(expected, actual));
            sweet::Data::Sphere2D::Shack local_shack;
            local_shack.sphere2d_radius = 1.0;
            sweet::Data::Sphere2D::Operators local_operators(&local, &local_shack);
            DataSpectral vorticity(&local), divergence(&local), recovered_vorticity(&local), recovered_divergence(&local);
            vorticity.spectral_setZero(); divergence.spectral_setZero();
            recovered_vorticity.spectral_setZero(); recovered_divergence.spectral_setZero();
            vorticity.spectral_set(2, 1, {0.2, 0.1});
            divergence.spectral_set(3, 2, {0.1, -0.05});
            DataGrid u(&local), v(&local);
            local_operators.vrtdiv_2_uv(vorticity, divergence, u, v);
            local_operators.uv_2_vrtdiv(u, v, recovered_vorticity, recovered_divergence);
            ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(vorticity, recovered_vorticity));
            ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(divergence, recovered_divergence));
        }
    }
}

INSTANTIATE_TEST_SUITE_P(Resolutions, Lifecycle, ::testing::Values(16, 32));
} // namespace
