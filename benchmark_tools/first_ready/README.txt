FIRST BENCHMARK READY: CPU/GPU SERVER BENCHMARK
==============================================

The runner builds and benchmarks the CURRENT sources on the server. It does
not require Git, a commit hash, a source archive, or a revision checkout.
By default the source directory is the repository containing this package;
--source can select another SWEET directory, including one with no .git folder.
CPU/GPU executables are built in that source tree's build/ directory. Runs and
results are written under --out. Source file hashes are recorded, and a source
change during a run prevents the run from being marked complete.

Requirements
------------
Linux server, allocated NVIDIA GPU, NVIDIA driver, CUDA Toolkit, Python >=3.11,
SCons and the activated MULE platform environment. The dependency
prefix must already contain compatible CPU SHTns, CUDA SHTns, and FFTW libraries.
This package does not install system dependencies or request a cluster allocation.
Activate the platform from the repository root with its usual activate.sh command.
Use a Python/SCons environment compatible with the source tree's MULE loader
(Python 3.11-3.14; its load_module usage does not support Python 3.15).

Before running:
    export CUDA_PATH=/usr/local/cuda
    export PATH="$CUDA_PATH/bin:$PATH"
    export LD_LIBRARY_PATH="$CUDA_PATH/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    export MULE_LOCAL_SOFTWARE_ENV_DIR=/absolute/path/to/SHTns-FFTW-prefix
Set CUDA_VISIBLE_DEVICES according to the allocation if the scheduler does not
already set it. Do not put CUDA driver stub directories in LD_LIBRARY_PATH.

Quick validation run (from repository root)
------------------------------------------
Review and copy the tolerance policy first:
    cp benchmark_tools/first_ready/tolerances.example.json /absolute/path/to/tolerances.json

The example numbers show syntax; they are not validated GPU acceptance limits.
Choose atol/rtol before running, separately for phi_pert, vrt and div, according
to precision, field units and the numerical accuracy requirement.

    bash benchmark_tools/first_ready/run.sh \
      --out /absolute/path/to/results/first-ready-quick \
      --tolerances /absolute/path/to/tolerances.json \
      --modes 32 --dt 5 --steps 100 --warmups 1 --repeats 3

Full initial experiment
-----------------------
    bash benchmark_tools/first_ready/run.sh \
      --out /absolute/path/to/results/first-ready-full \
      --tolerances /absolute/path/to/tolerances.json \
      --modes 32 64 128 --dt 5 --steps 300 --warmups 1 --repeats 10

The output path must not already exist. --deps can override
MULE_LOCAL_SOFTWARE_ENV_DIR. --timeout limits each simulation (default 1800 s);
--build-timeout limits each build (default 3600 s). --source selects the current
SWEET source directory. The runner resolves paths before changing cwd.

Plan without building or running a GPU job:
    bash benchmark_tools/first_ready/run.sh \
      --out /absolute/path/to/results/first-ready-plan --dry-run

Workflow
--------
1. Validate the server source directory and record its source file hashes.
2. Build CPU and GPU PDE_SWESphere2D binaries and the source tree's regression binary
   for each backend. Run both regression executables; require a successful PASS.
3. For every resolution, run CPU and GPU for the full requested simulation horizon
   with CSV output at the final time. Compare phi_pert, vrt and div. Reject
   missing/duplicate output, incorrect step counts, nonfinite values, mismatched
   grids and any point outside atol+rtol*abs(CPU). Accuracy failure stops timing.
4. Disable field output and run independent warmup processes, then measured
   repetitions. Alternate CPU/GPU order between repetitions. Use one thread,
   identical settings and the same server for both backends.
5. Save trial data, timing distributions and CPU/GPU speedups.

Mode counts must be multiples of eight and >=8. A count M corresponds to
lmax=mmax=M-1. The physical grid is fixed at 3M longitude x 3M/2 latitude points,
so CPU/GPU grids match and nlat is divisible by four. The Galewsky benchmark,
ERK(ln,order=2), dt, steps and instability checks are identical between backends.
The default dt is a starting point, not a stability guarantee at all resolutions.
An unstable configuration fails; reduce dt and document the new experiment.

Artifacts
---------
request.json                 Source directory, parameters and tolerances.
source-manifest.json         SHA-256 of source/header/MULE files and SConstruct.
build-*.log                  Application and regression build logs.
regression-cpu/gpu.log        Regression execution logs.
build-commands.json          Exact build commands.
build-environment.json        Relevant compiler, CUDA and MULE environment values.
*-info.txt                   Compiler, CUDA, GPU, CPU and operating system details.
accuracy/M*/cpu|gpu/          Raw field output, commands and run.log files.
accuracy.csv                 Per-resolution/per-field errors and pass/fail results.
performance/metadata.json     System information and SHA-256 of both executables.
performance/plan.csv          Ordered execution plan including warmups.
performance/trials.csv        All completed trials, including warmups.
performance/results.csv      Measured trials only.
performance/results.json     Measured results in JSON format.
performance/summary.csv       Median/min/max/sample standard deviation and speedups.
performance/summary.txt       Readable summary table.
COMPLETE.txt                 All requested accuracy and timing phases completed.
FAILED.txt                   Error details; partial runs are not completed experiments.

Interpretation
--------------
setup_s measures SWEET main_setup; timestepping_s measures main_timestepping.
ms_per_step = 1000*timestepping_s/steps; wall_s includes process startup, setup,
stepping, teardown and log output. Speedup is CPU median / GPU median, computed
separately for stepping and wall time. It is not the median of paired ratios.
Every trial is a new process: warmups do not remove per-process GPU plan or
initialization costs. Very short timings should use more steps. Repeats=10 is a
starting experimental policy, not a confidence guarantee. GPU sharing, CPU load,
frequency, power state and thermal conditions can affect the measurements.

This benchmark targets the path that transfers data for individual transforms; do not describe the
whole simulation as device-resident. Whole-program timings are not kernel-only
measurements and do not separate transfer cost. Use Nsight/profiler evidence to
confirm actual GPU calls and study transfers separately. Labels, binary names,
matching numerical output and nvidia-smi snapshots alone do not prove GPU execution.
The metadata explicitly leaves gpu_execution_verified=false.

The reported relative L2/RMSE use equal grid-point weights, not spherical area
weights. Source/compiler/library versions and allocation details should accompany
published results; archive this result directory and the dependency build records.

Local checks
------------
    python3 -m unittest discover -s benchmark_tools/first_ready -p 'test_*.py' -v
A real NVIDIA server run is still required to establish GPU accuracy/performance.

Validation performed
--------------------
Parser/comparison/tolerance unit checks and the measurement engine have been
validated locally. A short existing-CPU-binary measurement produced trial and
summary files. The no-Git source-directory workflow is also checked with
synthetic build/executable fixtures. These checks do not establish actual GPU
accuracy or performance; run the package on the allocated NVIDIA node.

SCons command not found
-----------------------
The runner accepts an installed scons executable or the SCons module available
through the selected Python interpreter. If neither is installed, create an
isolated environment on the server after activating MULE:
    python3 -m venv "$HOME/.venvs/sweet-benchmark"
    "$HOME/.venvs/sweet-benchmark/bin/python" -m pip install scons
    export PYTHON="$HOME/.venvs/sweet-benchmark/bin/python"
Use Python 3.11-3.14 for the current MULE loader. The benchmark scripts need no
other Python packages. Existing failed output directories must not be reused;
choose a new --out path when retrying.
