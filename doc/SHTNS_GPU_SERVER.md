# Sphere2D GPU: setup and validation

## Building on the server

This path requires an NVIDIA GPU, a driver, and the CUDA Toolkit. First load
an appropriate MULE platform with `source ./activate.sh PLATFORM_NAME`.
A GCC/Clang host compiler can also be used; SHTns CUDA support must be installed
separately from SWEET's GPU option. Choose a host compiler version compatible
with CUDA.

```bash
# From the source tree root, after activating the MULE environment:
export CUDA_PATH=/usr/local/cuda  # The actual Toolkit path on the server
export PATH="$CUDA_PATH/bin:$PATH"
export LD_LIBRARY_PATH="$CUDA_PATH/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

cd local_software
SWEET_SPHERE2D_GPU=enable ./install_shtns.sh FORCE
cd ..

scons --program=programs/PDE_SWESphere2D \
  --sphere2d-gpu=enable --threading=off \
  --rexi-thread-parallel-sum=disable --parallel-sdc-par-model=off
```

The SHTns 3.6 installation produces `libshtns_cuda.a` and `libshtns_cuda_omp.a`.
SWEET's single-threaded GPU path links the first archive, together with the
cufft/nvrtc/cudart/cuda libraries. A missing Toolkit or archive produces a
descriptive error. Do not add the driver stub directory to LD_LIBRARY_PATH.
For GPU access, run on an allocated GPU node in the cluster; a GPU is not
required on the build node.

CPU builds use `--sphere2d-gpu=disable`. GPU binary names contain `_spgpu`;
CPU and GPU outputs do not overwrite each other. Since the SCons source file
list has been updated, use the rebuilt output rather than an existing binary.

## Transform selection

- In GPU builds, DataSpectral transforms without an explicit argument use the GPU.
- An explicit `false` selects the CPU transform, including in GPU builds.
- An explicit `true` raises an error in CPU builds; there is no silent CPU fallback.
- Operators transforms use the CPU or GPU according to the build option.
- The GPU plan uses a theta/latitude-contiguous grid; nlat must be a multiple of 4.
- A single SHTns GPU plan is not used for concurrent transforms. Threading,
  parallel REXI summation, and parallel SDC transform options are therefore
  rejected in GPU mode.
- Each Sphere2D config owns two grid and two spectral CUDA scratch buffers.
  Transforms using that plan reuse the buffers; clearing or replacing the plan
  frees them. Release fields referencing the old grid before reconfiguring.
- The rest of the computation runs on the CPU. H2D/D2H copies and synchronization
  remain at the transform boundaries; speedup must be measured separately.

## Correctness checks

```bash
python3 tests/test_sphere2d_gpu_options.py

# CPU regression binary:
scons --program=tests/core_sphere2d_backend \
  --sphere2d-gpu=disable --threading=off --parallel-sdc-par-model=off

# GPU regression binary (run on a GPU node):
scons --program=tests/core_sphere2d_backend \
  --sphere2d-gpu=enable --threading=off \
  --rexi-thread-parallel-sum=disable --parallel-sdc-par-model=off
```

Run the generated `build/tests/core_sphere2d_backend_COMP...` binaries.
Successful output begins with `PASS:`. The test compares explicit CPU and
default-backend results, complex grid conversion, truncation, and scalar/vector
round-trip results. It alternates scalar and vector operations on the same plan
and repeats the checks with a different resolution. In the GPU test, the default
path uses real cu_* transforms.

For a short simulation, run the rebuilt `_spgpu` binary from a separate working
directory with these parameters:

```bash
/path/to/PDE_SWESphere2D_COMP..._spgpu... \
  --benchmark-name=galewsky '--timestepping-method=ERK(ln,order=2)' \
  -M=32 --dt=30 -t=60 -o=60 --instability-checks=1
```

The correctness test must pass first, followed by the short simulation and
CPU/GPU error comparison. Actual GPU performance is measured separately.

## Limits of local validation

The changes are tested on Apple Silicon with real CPU SHTns and a mock CUDA
runtime. Mock checks examine device pointer flow, CPU/GPU selection, and memory
cleanup; they do not establish actual CUDA compilation, CUDA ABI compatibility,
GPU numerical accuracy, or speedup. The tests above must run on an NVIDIA server.

The current MULE module loader uses the load_module API, which was removed in
Python 3.15; this change was checked with Python 3.14.
