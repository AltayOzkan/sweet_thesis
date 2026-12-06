SWEET GPU TEST WORKSPACE
========================

Purpose and current status
--------------------------
This suite covers the new Sphere2D CPU/GPU selection, transfers, and operator
changes. Three operator tests in cpp/test_operators.cpp are implemented. The
remaining 12 C++ test methods are empty, documented skeletons. The Python
integration test is implemented and parameterized over three fields.

The 12 empty C++ methods retain DISABLED_ and contain only comments. CTest
reports them as Disabled / Not Run; this does not mean they passed. The three
operator tests run with CPU/CUDA presets and skip explicitly in NONE/skeleton
mode, which has no SWEET backend. Without simulation executable paths, Python
reports three skipped cases; with paths, it runs and compares CPU/GPU output.
Do not use --gtest_also_run_disabled_tests on empty bodies: empty tests would
produce misleading passes. Implement each remaining test before removing DISABLED_.

Source status
-------------
Reference commit: AltayOzkan/sweet_thesis, f7bb57fb02fb694c266646c681f9a9ec5dd6be39.
https://github.com/AltayOzkan/sweet_thesis/commit/f7bb57fb02fb694c266646c681f9a9ec5dd6be39
The commit already includes core_sphere2d_backend.cpp and
test_sphere2d_gpu_options.py regression checks. Keep those checks and complete
the new tests independently here.
Location: /Users/altayozkan/Documents/Thesis/sweet_thesis/tests/gpu_gtest
CPU/CUDA presets use this repository's root by default. This suite does not
download SWEET sources or modify the existing regression tests.

See PARAMETER_AUDIT.txt for the source checks and CPU numerical probes.
The shared fixture contract is documented in support/test_environment.hpp.

Requirements and initial setup
------------------------------
CMake >=3.24, a C++17 compiler, make, Python >=3.10, and venv/pip.
GoogleTest is located through an installed CMake package first; otherwise,
the pinned revision from the official quickstart is downloaded. Initial
GoogleTest downloads and pytest installation require internet access.

From this directory:
    bash setup.sh
    ctest --preset skeleton
    .venv/bin/python -m pytest

To set up only the C++ environment:
    cmake --preset skeleton
    cmake --build --preset skeleton
    ctest --preset skeleton

With an offline GoogleTest source tree:
    cmake --preset skeleton -DFETCHCONTENT_SOURCE_DIR_GOOGLETEST=/path/to/googletest
Alternatively, specify an installed package using GTest_DIR / CMAKE_PREFIX_PATH.

Files
-----
CMakeLists.txt / CMakePresets.json: GoogleTest, CTest, and NONE/CPU/CUDA modes.
support/test_environment.hpp: optional SWEET includes and shared setup space.
cpp/test_spectral.cpp: 7 scalar transform/data preservation/truncation methods.
cpp/test_operators.cpp: 3 implemented vector/gradient tests and their local fixture.
cpp/test_backend.cpp: 3 backend selection/error methods.
cpp/test_lifecycle.cpp: 2 repetition/plan cleanup methods.
python/test_short_simulation.py: completed end-to-end checks for three fields.
setup.sh: builds C++ tests and creates an isolated Python .venv environment.
requirements-dev.txt / pytest.ini: Python test dependency and discovery settings.

Linking actual SWEET sources
---------------------------
NONE/skeleton builds only the GoogleTest skeleton; it does not run SWEET or CUDA.
CPU/CUDA presets compile SWEET's Sphere2D and Sphere2DComplex sources into a
separate static library linked to the test executable. They do not modify the
application's SCons build. This target is for single-threaded Sphere2D unit
tests; it does not replace the full SWEET program or all SCons options.

Select the SHTns/FFTW installation for the current checkout:
    export SWEET_DEPS_DIR=/absolute/path/to/dependencies
    cmake --preset cpu
    cmake --build --preset cpu
    ctest --preset cpu

SWEET_DEPS_DIR must contain include/shtns.h, include/fftw3.h, and libshtns/libfftw3
under lib/. CUDA mode additionally requires shtns_cuda.h and libshtns_cuda.
CPU and CUDA use separate build directories.
For another checkout, use:
    cmake --preset cpu -DSWEET_SOURCE_DIR=/path/to/checkout
Refresh the cache after changing the source or dependency prefix:
    cmake --fresh --preset cpu

On an NVIDIA server with a compatible host compiler and CUDA Toolkit:
    export CUDAToolkit_ROOT=/usr/local/cuda
    cmake --preset cuda
    cmake --build --preset cuda
    ctest --preset cuda

Run CUDA tests on a node with an allocated GPU. Actual NVIDIA CUDA tests cannot
run on Apple Silicon. Missing hardware/dependencies do not count as a pass.

Implementing a test
-------------------
1. Set the source/dependency paths above and build the CPU/CUDA target.
2. Arrange the input described in the method comments. Config must outlive all
   dependent DataGrid/DataSpectral and Operators objects; destruction is reversed.
3. Call the operation, check dimensions and finite values, and write assertions.
4. Remove DISABLED_. Start by completing one method.
5. For example, run only Spectral tests:
       ./build/cpu/sphere2d_tests --gtest_filter='Spectral.*'
6. Use GTEST_SKIP for CUDA-only tests in CPU mode; skip CPU-only rejection tests
   in CUDA mode. Give an explicit skip reason. Do not enable a SWEET test in
   NONE mode; select CPU or CUDA.

Add shared setup/comparison helpers to test_environment.hpp as needed. There
is no shared setup in that header; operator tests have a local fixture. If you replace TEST with TEST_F, implement the
fixture's SetUp/TearDown yourself as well.

Expected test behavior
----------------------
Spectral.ZeroFieldCpuGpuAgreement:
  Zero field -> zero, finite coefficients; both backends agree.
Spectral.ConstantFieldRoundTrip:
  Recover the constant field; only its constant mode is nonzero.
Spectral.SingleHarmonicCpuGpuAgreement:
  Forward/inverse transforms of one complex mode with m > 0; grid/coefficient agreement.
Spectral.ComplexGridMatchesRealGrid:
  The complex representation of a real field has the same real part and zero imaginary part.
Spectral.AnalysisPreservesInputGrid:
  Analysis preserves the source despite SHTns's destructive operation.
Spectral.SynthesisPreservesInputCoefficients:
  toGrid, getSphere2DDataGrid, and the complex path preserve source coefficients.
Spectral.TruncationCpuGpuAgreement:
  CPU/GPU truncation gives the same expected result for representable modes.
Operators.VectorRoundTripRecoversVorticityAndDivergence:
  Recover both fields through vrt/div -> u/v -> vrt/div, excluding the n = 0 nullspace.
Operators.GradientMatchesAnalyticalField:
  For phi=cos(lat)*cos(lon), check u=-sin(lon)/R and
  v=-sin(lat)*cos(lon)/R, with radian angles and an explicit R > 0.
Operators.GradientScalesWithInverseRadius:
  Call grad_2_vec(phi,u,v,R) and grad_2_vec(phi,u2,v2,2*R) on one Config.
  The required fourth argument controls radius; doubling it halves the output.
Backend.DefaultSelectsCompiledBackend:
  The no-argument overload agrees with the expected backend. Verify actual GPU
  calls separately using a profiler; equal results alone do not rule out CPU fallback.
Backend.ExplicitCpuWorksInCudaBuild:
  The false overload performs actual CPU analysis in a CUDA build; no empty early return.
Backend.ExplicitGpuRejectedInCpuBuild:
  The true overload explicitly fails in a CPU build; test fatal behavior in a death-test subprocess (SWEETErrorFatal raises SIGABRT).
Lifecycle.RepeatedTransformsRemainCorrect:
  Check repeated transforms for error growth, NaN/Inf, and source corruption.
Lifecycle.RepeatedConfigSetupAndCleanup:
  Release GPU plans and data in the correct order across scopes.
Python.test_short_simulation_cpu_gpu_agreement:
  Compare CPU/CUDA Galewsky output in separate directories at the same time and grid.

Numerical comparison rules
--------------------------
Use CPU results as a reference, but CPU=GPU alone cannot catch a shared bug.
Also use constant fields and analytical harmonics.
For each point, check isfinite first, then:
    abs(actual-reference) <= atol+rtol*abs(reference)
Do not rely only on relative error near a zero reference. Check coefficients
and grid dimensions. Do not assume a random grid field is band-limited: for a
round trip, generate spectral data or use an analytically representable field.
The existing regression test uses an absolute tolerance of 1e-9; do not copy it
to every physical variable. Justify tolerances using precision, harmonic degree,
amplitude, and units. For complex coefficients, compare absolute differences or
check real/imaginary components.

Memory checks and short simulation
---------------------------------
Numerically correct lifecycle tests do not prove the absence of leaks.
After implementing and enabling these tests, run on the NVIDIA server:
    compute-sanitizer --tool memcheck --leak-check full --error-exitcode 1 \
      ./build/cuda/sphere2d_tests --gtest_filter='Lifecycle.*'

The Python integration test is implemented. See PYTHON_TEST_GUIDE.txt for usage,
tolerances, logs, and error handling. The remaining 12 C++ test implementations are left to you.
Build simulation executables separately using the current SWEET SCons environment.
Keep correctness tolerances separate from speedup expectations; timing belongs
in a separate benchmark.

References
----------
https://google.github.io/googletest/quickstart-cmake.html
https://google.github.io/googletest/advanced.html
https://google.github.io/googletest/reference/assertions.html
https://docs.pytest.org/en/stable/how-to/skipping.html

Implemented operator tests
--------------------------
Run from this directory after building the CPU target:
    ctest --preset cpu -R '^Operators\.'
The CUDA equivalent is:
    ctest --preset cuda -R '^Operators\.'
The fixture uses 48 x 24 grid points, 16 x 16 spectral mode counts (lmax=15),
and one thread. It checks the configured dimensions and layout stride before
using data. The gradient test uses phi=cos(lat)*cos(lon), explicit radius 2.5,
and independent eastward/northward analytical derivatives. The radius test
uses R=2 and 2R=4 and rejects an all-zero result. The vector test initializes
all coefficients and uses distinct nonzero vrt/div modes, excluding n=0.
All outputs must be finite. Comparisons use absolute tolerance 1e-11 plus
relative tolerance 1e-10 for these small dimensionless fields only. These
limits passed on CPU; actual CUDA numerical verification remains pending.
