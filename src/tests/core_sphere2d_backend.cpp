/*
 * Regression checks for explicit CPU selection and the compiled default backend.
 * MULE_SCONS_OPTIONS: --sphere2d-spectral-space=enable
 */
#include <sweet/Data/Sphere2D/DataSpectral.hpp>
#include <sweet/Data/Sphere2D/Operators.hpp>
#include <sweet/Data/Sphere2DComplex/DataGrid.hpp>
#include <sweet/Data/Sphere2D/Helpers/Helpers_Integral.hpp>
#include <cmath>
#include <iostream>
#include <stdexcept>

using namespace sweet::Data::Sphere2D;
static void require(bool ok, const char *message) {
    if (!ok) throw std::runtime_error(message);
}
static void same_grid(const DataGrid &a, const DataGrid &b) {
    for (std::size_t i=0; i<a.sphere2DDataConfig->grid_number_elements; ++i)
        require(std::abs(a.grid_space_data[i]-b.grid_space_data[i])<1e-9,
                "CPU/default grid mismatch");
}
static void same_spectral(const DataSpectral &a, const DataSpectral &b) {
    for (int i=0; i<a.sphere2DDataConfig->spectral_array_data_number_of_elements; ++i)
        require(std::abs(a.spectral_space_data[i]-b.spectral_space_data[i])<1e-9,
                "Spectral round-trip mismatch");
}
static void check_transforms(Config &cfg) {
    DataGrid grid(&cfg,2.0);
    DataSpectral from_cpu(&cfg);
    from_cpu.spectral_setZero();
    from_cpu.loadSphere2DDataGrid(grid,false);
    require(std::abs(from_cpu.spectral_space_data[0])>1.0,
            "Explicit CPU analysis returned without transforming");
    same_grid(grid,from_cpu.toGrid(false));
    DataSpectral from_default(grid);
    same_spectral(from_cpu,from_default);
    // Include a nonconstant harmonic when comparing both synthesis paths.
    from_cpu.spectral_set(2,1,std::complex<double>(0.3,0.1));
    const DataGrid cpu=from_cpu.toGrid(false);
    same_grid(cpu,from_cpu.toGrid());
    same_grid(cpu,from_cpu.getSphere2DDataGrid(false));
    same_grid(cpu,from_cpu.getSphere2DDataGrid());
    auto complex_cpu=from_cpu.getSphere2DDataGridComplex(false);
    auto complex_default=from_cpu.getSphere2DDataGridComplex();
    for (std::size_t i=0; i<cfg.grid_number_elements; ++i) {
        require(std::abs(complex_cpu.grid_space_data[i]-std::complex<double>(cpu.grid_space_data[i],0))<1e-9,
                "Real-to-complex conversion mismatch");
        require(std::abs(complex_default.grid_space_data[i]-complex_cpu.grid_space_data[i])<1e-9,
                "Default complex conversion mismatch");
    }
    DataSpectral trunc_cpu(from_cpu), trunc_default(from_cpu);
    trunc_cpu.spectral_truncate(false);
    trunc_default.spectral_truncate();
    same_spectral(from_cpu,trunc_cpu);
    same_spectral(trunc_cpu,trunc_default);
    Helpers_Integral integral;
    integral.setup(&cfg,0);
    require(std::abs(integral.compute_zylinder_integral(from_cpu)-8.0*M_PI)<1e-8,
            "Gaussian integral mismatch for the selected grid layout");
    Shack shack;
    Operators ops(&cfg,&shack);
    same_grid(cpu,ops.scalar_spectral_2_physical(from_cpu));
    same_spectral(from_cpu,ops.scalar_grid_2_spectral(cpu));
    DataSpectral vrt(&cfg), div(&cfg);
    vrt.spectral_setZero(); div.spectral_setZero();
    vrt.spectral_set(2,1,std::complex<double>(0.2,0.1));
    div.spectral_set(3,2,std::complex<double>(0.1,-0.05));
    DataGrid u(&cfg),v(&cfg);
    ops.vrtdiv_2_uv(vrt,div,u,v);
    DataSpectral vrt_back(&cfg),div_back(&cfg);
    ops.uv_2_vrtdiv(u,v,vrt_back,div_back);
    same_spectral(vrt,vrt_back); same_spectral(div,div_back);

    // Alternate vector and scalar calls on the same plan with fresh inputs.
    const DataSpectral original(from_cpu);
    for (double scale : {-2.0, 0.5}) {
        const DataSpectral scaled_vrt = vrt * scale;
        const DataSpectral scaled_div = div * scale;
        ops.vrtdiv_2_uv(scaled_vrt,scaled_div,u,v);
        same_grid(cpu,from_cpu.toGrid());
        ops.uv_2_vrtdiv(u,v,vrt_back,div_back);
        same_spectral(scaled_vrt,vrt_back);
        same_spectral(scaled_div,div_back);
        same_spectral(original,from_cpu);
    }
}

int main() {
    Config cfg;
    for (int modes : {16, 32}) {
        int nx=0, ny=0;
        require(cfg.setupAutoGridSpace(modes,modes,&nx,&ny,
                sweet::Tools::TransformationPlans::QUICK,0,1), "Config setup failed");
        check_transforms(cfg);
#if !SWEET_USE_SPHERE2D_GPU
        cfg.clear();
#endif
    }
    cfg.clear();
    cfg.clear();
    std::cout << "PASS: CPU/default transforms, scalar/vector buffer reuse and plan reconfiguration\n";
}
