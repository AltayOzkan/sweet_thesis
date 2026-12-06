#pragma once

#include <gtest/gtest.h>
#include <sweet/Data/Sphere2D/DataSpectral.hpp>
#include <sweet/Data/Sphere2D/Operators.hpp>
#include <sweet/Data/Sphere2DComplex/DataGrid.hpp>
#include <cmath>
#include <complex>
#include <cstddef>
#include <vector>

namespace sweet_tests {

class SphereFixture : public ::testing::Test {
protected:
    using Config = sweet::Data::Sphere2D::Config;
    using DataGrid = sweet::Data::Sphere2D::DataGrid;
    using DataSpectral = sweet::Data::Sphere2D::DataSpectral;

    // Tolerances apply to the dimensionless fields used in these unit tests.
    static constexpr double kAbsoluteTolerance = 1e-11;
    static constexpr double kRelativeTolerance = 1e-10;
    static constexpr bool kDefaultGpu = SWEET_USE_SPHERE2D_GPU != 0;

    Config config;
    sweet::Data::Sphere2D::Shack shack;
    sweet::Data::Sphere2D::Operators operators;

    virtual int Modes() const { return 16; }

    void SetUp() override {
        const int modes = Modes();
        ASSERT_TRUE(config.setup(3 * modes, 3 * modes / 2, modes, modes,
            sweet::Tools::TransformationPlans::QUICK, 0, 1));
        ASSERT_EQ(config.grid_num_lon, 3 * modes);
        ASSERT_EQ(config.grid_num_lat, 3 * modes / 2);
        ASSERT_EQ(config.spectral_modes_n_max, modes - 1);
        ASSERT_EQ(config.spectral_modes_m_max, modes - 1);
        ASSERT_GE(config.grid_number_elements,
                  static_cast<std::size_t>(config.grid_num_lon) * config.grid_num_lat);
#if SPHERE2D_DATA_GRID_LAYOUT == SPHERE2D_DATA_LAT_CONTIGUOUS
        ASSERT_EQ(config.shtns->nlat_padded,
                  static_cast<unsigned int>(config.grid_num_lat));
#endif
        shack.sphere2d_radius = 1.0;
        operators.setup(&config, &shack);
    }

    std::vector<bool> Selections() const {
#if SWEET_USE_SPHERE2D_GPU
        return {false, true};
#else
        return {false};
#endif
    }

    std::size_t Index(int longitude, int latitude) const {
#if SPHERE2D_DATA_GRID_LAYOUT == SPHERE2D_DATA_LAT_CONTIGUOUS
        return static_cast<std::size_t>(longitude) * config.grid_num_lat + latitude;
#else
        return static_cast<std::size_t>(latitude) * config.grid_num_lon + longitude;
#endif
    }

    double Longitude(int index) const {
        return 2.0 * std::acos(-1.0) * index / config.grid_num_lon;
    }

    void FillAnalyticalField(DataGrid &grid) const {
        grid.grid_update_lambda([](double lon, double lat, double &value) {
            value = std::cos(lat) * std::cos(lon) + 0.25 * std::sin(lat);
        });
    }

    void FillSpectral(DataSpectral &spectral) const {
        spectral.spectral_setZero();
        spectral.spectral_set(0, 0, {0.5, 0.0});
        spectral.spectral_set(2, 1, {0.3, 0.1});
        spectral.spectral_set(Modes() - 1, Modes() - 2, {-0.2, 0.05});
    }

    void ExpectFiniteGrid(const DataGrid &grid) const {
        for (int j = 0; j < config.grid_num_lat; ++j) {
            for (int i = 0; i < config.grid_num_lon; ++i) {
                SCOPED_TRACE(::testing::Message() << "longitude=" << i << ", latitude=" << j);
                ASSERT_TRUE(std::isfinite(grid.grid_space_data[Index(i, j)]));
            }
        }
    }

    void ExpectGridNear(const DataGrid &expected, const DataGrid &actual,
                        double atol = kAbsoluteTolerance,
                        double rtol = kRelativeTolerance) const {
        ASSERT_EQ(expected.sphere2DDataConfig->grid_num_lon, actual.sphere2DDataConfig->grid_num_lon);
        ASSERT_EQ(expected.sphere2DDataConfig->grid_num_lat, actual.sphere2DDataConfig->grid_num_lat);
        for (int j = 0; j < config.grid_num_lat; ++j) {
            for (int i = 0; i < config.grid_num_lon; ++i) {
                SCOPED_TRACE(::testing::Message() << "longitude=" << i << ", latitude=" << j);
                const auto index = Index(i, j);
                const double reference = expected.grid_space_data[index];
                const double result = actual.grid_space_data[index];
                ASSERT_TRUE(std::isfinite(reference) && std::isfinite(result));
                EXPECT_LE(std::abs(result - reference), atol + rtol * std::abs(reference));
            }
        }
    }

    void ExpectSpectralNear(const DataSpectral &expected, const DataSpectral &actual,
                            double atol = kAbsoluteTolerance,
                            double rtol = kRelativeTolerance) const {
        ASSERT_EQ(expected.sphere2DDataConfig->spectral_array_data_number_of_elements,
                  actual.sphere2DDataConfig->spectral_array_data_number_of_elements);
        for (int n = 0; n < config.spectral_array_data_number_of_elements; ++n) {
            SCOPED_TRACE(::testing::Message() << "spectral index=" << n);
            const auto reference = expected.spectral_space_data[n];
            const auto result = actual.spectral_space_data[n];
            ASSERT_TRUE(std::isfinite(reference.real()) && std::isfinite(reference.imag()));
            ASSERT_TRUE(std::isfinite(result.real()) && std::isfinite(result.imag()));
            EXPECT_LE(std::abs(result - reference), atol + rtol * std::abs(reference));
        }
    }
};

class ParameterizedSphereFixture : public SphereFixture,
                                   public ::testing::WithParamInterface<int> {
protected:
    int Modes() const override { return GetParam(); }
};

} // namespace sweet_tests
