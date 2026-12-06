#include "test_environment.hpp"

namespace {
class Operators : public sweet_tests::SphereFixture {};

TEST_F(Operators, VectorRoundTripRecoversVorticityAndDivergence) {
    // Distinct modes exercise both components. The n=0 nullspace is excluded.
    DataSpectral vorticity(&config), divergence(&config);
    vorticity.spectral_setZero();
    divergence.spectral_setZero();
    vorticity.spectral_set(2, 1, std::complex<double>(0.2, 0.1));
    divergence.spectral_set(3, 2, std::complex<double>(0.1, -0.05));
    const DataSpectral expected_vorticity(vorticity);
    const DataSpectral expected_divergence(divergence);
    DataGrid u(&config), v(&config);

    operators.vrtdiv_2_uv(vorticity, divergence, u, v);
    ASSERT_NO_FATAL_FAILURE(ExpectFiniteGrid(u));
    ASSERT_NO_FATAL_FAILURE(ExpectFiniteGrid(v));
    DataSpectral recovered_vorticity(&config), recovered_divergence(&config);
    recovered_vorticity.spectral_setZero();
    recovered_divergence.spectral_setZero();
    operators.uv_2_vrtdiv(u, v, recovered_vorticity, recovered_divergence);

    ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(expected_vorticity, recovered_vorticity));
    ASSERT_NO_FATAL_FAILURE(ExpectSpectralNear(expected_divergence, recovered_divergence));
}

TEST_F(Operators, GradientMatchesAnalyticalField) {
    // phi=cos(latitude)*cos(longitude). Use radians and eastward/northward
    // components: u=-sin(longitude)/R, v=-sin(latitude)*cos(longitude)/R.
    DataGrid field(&config), u(&config), v(&config);
    field.grid_update_lambda([](double lon, double lat, double &value) {
        value = std::cos(lat) * std::cos(lon);
    });
    DataSpectral phi(&config);
    phi.spectral_setZero();
    phi.loadSphere2DDataGrid(field);  // Select the backend compiled into the suite.
    constexpr double radius = 2.5;

    operators.grad_2_vec(phi, u, v, radius);
    ASSERT_NO_FATAL_FAILURE(ExpectFiniteGrid(u));
    ASSERT_NO_FATAL_FAILURE(ExpectFiniteGrid(v));
    for (int j = 0; j < config.grid_num_lat; ++j) {
        for (int i = 0; i < config.grid_num_lon; ++i) {
            SCOPED_TRACE(::testing::Message() << "longitude=" << i << ", latitude=" << j);
            const double expected_u = -std::sin(Longitude(i)) / radius;
            const double expected_v = -std::sin(config.lat[j]) * std::cos(Longitude(i)) / radius;
            EXPECT_NEAR(u.grid_space_data[Index(i, j)], expected_u,
                        kAbsoluteTolerance + kRelativeTolerance * std::abs(expected_u));
            EXPECT_NEAR(v.grid_space_data[Index(i, j)], expected_v,
                        kAbsoluteTolerance + kRelativeTolerance * std::abs(expected_v));
        }
    }
}

TEST_F(Operators, GradientScalesWithInverseRadius) {
    DataGrid field(&config), u(&config), v(&config), u2(&config), v2(&config);
    field.grid_update_lambda([](double lon, double lat, double &value) {
        value = std::cos(lat) * std::cos(lon);
    });
    DataSpectral phi(&config);
    phi.spectral_setZero();
    phi.loadSphere2DDataGrid(field);
    constexpr double radius = 2.0;

    operators.grad_2_vec(phi, u, v, radius);
    operators.grad_2_vec(phi, u2, v2, 2.0 * radius);
    ASSERT_NO_FATAL_FAILURE(ExpectFiniteGrid(u));
    ASSERT_NO_FATAL_FAILURE(ExpectFiniteGrid(v));
    ASSERT_NO_FATAL_FAILURE(ExpectFiniteGrid(u2));
    ASSERT_NO_FATAL_FAILURE(ExpectFiniteGrid(v2));
    double maximum_component = 0.0;
    for (int j = 0; j < config.grid_num_lat; ++j) {
        for (int i = 0; i < config.grid_num_lon; ++i) {
            SCOPED_TRACE(::testing::Message() << "longitude=" << i << ", latitude=" << j);
            const auto index = Index(i, j);
            const double expected_u = u.grid_space_data[index] / 2.0;
            const double expected_v = v.grid_space_data[index] / 2.0;
            EXPECT_NEAR(u2.grid_space_data[index], expected_u,
                        kAbsoluteTolerance + kRelativeTolerance * std::abs(expected_u));
            EXPECT_NEAR(v2.grid_space_data[index], expected_v,
                        kAbsoluteTolerance + kRelativeTolerance * std::abs(expected_v));
            maximum_component = std::fmax(maximum_component, std::abs(u.grid_space_data[index]));
            maximum_component = std::fmax(maximum_component, std::abs(v.grid_space_data[index]));
        }
    }
    // Prevent an implementation returning zero everywhere from passing scaling alone.
    EXPECT_GT(maximum_component, 0.1);
}

} // namespace
