Sphere2D Regression Tests
=========================

Scope
-----
The suite checks scalar transforms, complex grid output, spectral truncation,
source preservation, vector operators, backend selection, and resource lifecycle.
The existing core_sphere2d_backend regression executable is built and run too.
The suite does not modify production sources or the existing regression source.

Every C++ test links real SWEET sources. CPU and CUDA are the two supported
backends. Missing dependencies fail configuration; unavailable GPU resources
fail CUDA tests rather than silently selecting the CPU.

Requirements
------------
- CMake >= 3.24, a C++17 compiler, make, and Python >= 3.10 with venv/pip.
- SHTns and FFTW installed under one prefix with include/ and lib/ directories.
- CUDA mode: NVIDIA CUDA Toolkit, shtns_cuda.h, libshtns_cuda, and an allocated
  NVIDIA GPU for execution. Use compatible SHTns, CUDA, and host compiler versions.
- GoogleTest: an installed CMake package, or internet access for the pinned
  source revision. An offline source tree can be supplied through
  -DFETCHCONTENT_SOURCE_DIR_GOOGLETEST=/path/to/googletest.

CPU setup and execution
-----------------------
From tests/gpu_gtest:
    export SWEET_DEPS_DIR=/absolute/path/to/SHTns-and-FFTW-prefix
    bash setup.sh cpu
    ctest --preset cpu
    .venv/bin/python -m pytest

setup.sh also accepts MULE_LOCAL_SOFTWARE_ENV_DIR if SWEET_DEPS_DIR is unset.
It creates .venv locally and installs requirements-dev.txt. PYTHON can select
another Python executable. The SWEET source root defaults to the current repo.
For another checkout, pass -DSWEET_SOURCE_DIR=/absolute/path/to/checkout to CMake.

Equivalent C++ commands without Python environment setup:
    cmake --preset cpu
    cmake --build --preset cpu
    ctest --preset cpu

Use cmake --fresh --preset cpu after changing the dependency prefix or library
installation, so cached include/library paths do not point to the old version.

CPU memory and undefined-behavior checks
---------------------------------------
    cmake --preset cpu-asan
    cmake --build --preset cpu-asan
    ctest --preset cpu-asan

This instruments the SWEET sources built by this suite, plus its executables,
with AddressSanitizer and UndefinedBehaviorSanitizer. External SHTns/FFTW
libraries are not rebuilt with instrumentation. This is not a GPU leak check.

CUDA setup and execution
------------------------
Activate the server's SWEET/CUDA runtime environment and select an allocated GPU:
    export SWEET_DEPS_DIR=/absolute/path/to/CUDA-SHTns-and-FFTW-prefix
    export CUDAToolkit_ROOT=/usr/local/cuda
    bash setup.sh cuda
    ctest --preset cuda

Set CUDA_VISIBLE_DEVICES according to the cluster allocation if needed. The
CUDA target links shtns_cuda, cufft, nvrtc, cudart, and the CUDA driver. Tests
use one thread and do not share a plan between simultaneous transformations.
For device memory checks:
    compute-sanitizer --tool memcheck --leak-check full --error-exitcode 1 \
      ./build/cuda/sphere2d_tests --gtest_filter='Resolutions/Lifecycle.*'

Coverage
--------
C++: 38 shared GoogleTest instances, one existing regression executable, and
one CudaBuffer host-contract executable (40 CPU CTest entries). The CUDA build
adds two CudaBufferDevice cases (42 CTest entries).

File                         Checks
cpp/test_spectral.cpp        Zero/constant fields, low/high harmonics including
                             m=0 and m=n, complex output, source preservation,
                             and spectral truncation at 16/32 mode counts.
cpp/test_operators.cpp       Vorticity/divergence round-trip, analytical gradient,
                             and inverse-radius scaling.
cpp/test_backend.cpp         Default versus explicit backend agreement, explicit
                             CPU selection in a CUDA build, and five rejected
                             GPU-requesting overloads in a CPU build.
cpp/test_lifecycle.cpp       100 sequential round-trips and 10 configuration
                             setup/cleanup cycles at each resolution.
ExistingRegression          Current src/tests/core_sphere2d_backend.cpp checks.

The 16/32 mode counts mean lmax=mmax=15/31. Corresponding grids are 48x24 and
96x48 (longitude x latitude), satisfying the current nlat multiple-of-four
requirement. Grid comparisons use physical samples in the configured layout;
allocation padding is excluded. Unsupported latitude strides fail explicitly.

The CPU build skips only the case specific to explicit CPU selection inside a
CUDA build. The CUDA build skips only the CPU-build GPU-rejection case.
All other C++ cases must execute successfully. List and filter tests with:
    ./build/cpu/sphere2d_tests --gtest_list_tests
    ctest --preset cpu -R '^Operators\.'

Python unit tests validate CSV parsing, malformed/nonfinite input rejection,
coordinate and shape matching, absolute/relative tolerance boundaries, output
time selection, tolerance configuration, executable paths, subprocess errors,
and subprocess isolation/logging. GPU integration cases are excluded by default.
Select them explicitly as documented in PYTHON_TEST_GUIDE.txt; missing required
configuration then fails the tests.

Numerical references and tolerances
-----------------------------------
Scalar tests use zero and constant fields, orthonormal harmonic normalization,
and independently specified spectral coefficients. Gradient tests use
phi=cos(latitude)*cos(longitude), with eastward u=-sin(longitude)/R and
northward v=-sin(latitude)*cos(longitude)/R. All angles are radians.
The scaling test varies the explicit fourth grad_2_vec argument between R and 2R.
Round-trip tests exclude the n=0 vector nullspace and reject nonfinite results.

Small dimensionless unit-test fields use:
    abs(actual-reference) <= 1e-11 + 1e-10*abs(reference)
Preservation tests require zero difference. These limits are not physical-field
simulation tolerances. The integration harness requires separate explicit
atol/rtol values for phi_pert, vrt, and div.

Numerical CPU/GPU agreement does not prove which hardware executed a transform.
Verify actual GPU calls separately using a profiler. A two-step simulation is a
smoke test, not a long-time stability or convergence study. Passing this suite
provides regression evidence for the covered behavior, not an exhaustive proof
that every SWEET feature is unchanged. The separate Memory/CudaBuffer template
is outside this Sphere2D wrapper suite.

Existing build-option tests
---------------------------
The repository also provides:
    python3.14 tests/test_sphere2d_gpu_options.py
Run this from the repository root with its MULE environment available. Its
current module loader requires Python <= 3.14; the independent comparison
harness in this directory does not use that loader.

Results and reports
-------------------
Latest validation: 6 December 2026, macOS Apple Silicon, AppleClang 21,
CMake 4.4.3, Python 3.15.2, pytest 9.2.0.

Check                                      Result
CPU CTest                                  28 passed, 1 backend-specific skip
CPU AddressSanitizer/UndefinedBehaviorSanitizer
                                           28 passed, 1 backend-specific skip
Python local regression checks             29 passed; 3 GPU cases deselected
Existing MULE build-option tests            4 passed under Python 3.14
Explicit GPU run without executable paths   Failed as required

The existing core_sphere2d_backend source was preserved. The final short-run
command was exercised with the existing local CPU PDE_SWESphere2D executable:
all three final fields were finite, 96 x 48, and present at t=60. This smoke
run used the existing local application build, not a new full SCons build.
The comparison harness also accepted matching synthetic output and rejected
injected numerical and shape errors. Synthetic checks are not GPU validation.
No NVIDIA CUDA build, actual GPU numerical run, or device leak check has been
performed on this machine. Those checks must run on the NVIDIA target.
To write machine-readable reports:
    mkdir -p reports
    ctest --preset cpu --output-junit reports/cpu.xml
    .venv/bin/python -m pytest --junitxml=reports/python.xml
Build outputs, virtual environments, caches, and reports are ignored by Git.

Current CudaBuffer integration coverage
---------------------------------------
The shared operator tests now exercise both scalar conversion overloads,
separate uv_2_vort/uv_2_div conversions, and output reuse across nonzero/zero
fields. These run against the current Sphere2D sources in CPU/CUDA builds.
CudaBuffer.HostContract is included in the main CTest run and sanitizer build;
it validates buffer ownership, typed transfers, capacity, bounds, and failure
rollback using the mock runtime. It does not execute CUDA device operations.
The CUDA build additionally includes CudaBufferDevice tests for complex-valued
transfers after reserve/move, partial transfers, and resize preservation on real
device allocations. Run these on the NVIDIA target:
    ctest --preset cuda -R 'CudaBufferDevice|Operators'
    compute-sanitizer --tool memcheck --leak-check full --error-exitcode 1 \
      ./build/cuda/sphere2d_tests --gtest_filter='CudaBufferDevice.*:Operators.*:Resolutions/Lifecycle.*'
Latest local CPU and ASan/UBSan runs: 28 passed, 1 CUDA-build-only test skipped.
Actual CUDA execution remains unverified on this machine.

Merge regression checks
------------------------
cpp/test_merge_regressions.cpp adds 11 CTest cases shared by CPU and CUDA builds:
- Dense spectra with nonzero coefficients across all degrees/orders at M=16,
  32 and 128; CPU-reference agreement, round-trip recovery, truncation, and
  exact preservation of host inputs. Zonal (m=0) coefficients are real.
- Interleaved scalar and vector transforms with positive, zero, and negative
  fields, reusing output objects and checking that source fields are preserved.
- Independent vorticity/divergence components, including zero after nonzero
  outputs, with harmonics close to the resolution limit.
- Alternating live M=16 and M=128 configurations, and continued use of an M=32
  configuration after other configurations have been destroyed.

Before merging, configure, rebuild and run the complete CPU suite and its
sanitizer variant from tests/gpu_gtest with SWEET_DEPS_DIR set:
    cmake --preset cpu
    cmake --build --preset cpu
    ctest --preset cpu
    cmake --preset cpu-asan
    cmake --build --preset cpu-asan
    ctest --preset cpu-asan
    .venv/bin/python -m pytest

On the allocated NVIDIA node, configure and rebuild the CUDA suite against
the same source revision, then run all CUDA cases and the new memory checks:
    cmake --preset cuda
    cmake --build --preset cuda
    ctest --preset cuda
    compute-sanitizer --tool memcheck --leak-check full --error-exitcode 1 \
      ./build/cuda/sphere2d_tests \
      --gtest_filter='MergeConfigurations.*:Resolutions/MergeRegression.*'

The full run_thesis.sh accuracy/timing workflow complements these tests; it
does not execute the GoogleTest suite. Preserve both sets of results. These
tests exercise current transform behavior; they do not prove allocation reuse
or speedup for a future persistent-buffer implementation. Those require
allocation counters or profiling after that implementation is added.

Merge regression validation: 12 December 2026, macOS Apple Silicon
CPU CTest: 39 passed, 1 CUDA-build-only test skipped.
CPU AddressSanitizer/UndefinedBehaviorSanitizer: 39 passed, same skip.
Python comparison tests: 29 passed, 3 NVIDIA integration cases deselected.
Benchmark comparison unit tests: 7 passed.
The builds used the current checkout's production sources and real CPU SHTns.
No actual CUDA execution or Compute Sanitizer run was performed locally.
