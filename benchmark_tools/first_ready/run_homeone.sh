#!/usr/bin/env bash
set -eo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd -- "$script_dir/../.." && pwd)"
tolerances="${1:-$script_dir/tolerances.example.json}"
run_id="$(date -u +%Y%m%dT%H%M%SZ)"
output="${2:-$repo/runs/thesis-$run_id}"
baseline_commit=32d0c71

if [[ "$(hostname -s)" != "x-wing0" ]]; then
    echo "Run this launcher on x-wing0 with an allocated GPU." >&2
    exit 1
fi

if [[ -f /nfs/c3po/software/init-scripts/main.sh && -z "${MULE_PLATFORM_ID:-}" ]]; then
    source /nfs/c3po/software/init-scripts/main.sh
fi
cd "$repo"
if [[ -z "${MULE_PLATFORM_ID:-}" ]]; then
    source ./activate.sh default_gcc
fi
set -eo pipefail
cd "$repo"

if [[ -z "${CUDA_VISIBLE_DEVICES:-}" ]]; then
    read -r -p "Assigned physical GPU index: " CUDA_VISIBLE_DEVICES </dev/tty
    [[ "$CUDA_VISIBLE_DEVICES" =~ ^[0-9]+$ ]]
    export CUDA_VISIBLE_DEVICES
fi
if [[ -z "${CUDA_PATH:-}" ]]; then
    nvcc="$(command -v nvcc)"
    CUDA_PATH="$(dirname "$(dirname "$(readlink -f "$nvcc")")")"
    export CUDA_PATH
fi
export PATH="$CUDA_PATH/bin:$PATH"
export LD_LIBRARY_PATH="$CUDA_PATH/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

test -f "$CUDA_PATH/include/cuda_runtime.h"
test -f "${MULE_LOCAL_SOFTWARE_ENV_DIR:?Activate your SWEET environment}/lib/libshtns_cuda.a"
command -v "${NSYS:-nsys}"
nvidia-smi
python="$(command -v "${PYTHON:-python3}")"
export PYTHON="$python"
"$python" -c 'import sys; sys.exit(0 if (3, 11) <= sys.version_info[:2] < (3, 15) else "Use Python 3.11 to 3.14 with SCons installed")'
test -f "$tolerances"
if [[ -f "$script_dir/tolerances.example.json" && "$tolerances" -ef "$script_dir/tolerances.example.json" ]]; then
    echo "Using the example accuracy tolerances. Supply a reviewed JSON file for thesis results."
fi

mkdir -p "$(dirname -- "$output")"
mkdir -- "$output"
output="$(cd -- "$output" && pwd)"

if [[ -z "${OLD_GPU:-}" ]]; then
    git cat-file -e "$baseline_commit^{commit}" || {
        echo "Fetch the baseline commit $baseline_commit or set OLD_GPU to its prebuilt GPU executable." >&2
        exit 1
    }
    baseline="$output/baseline"
    mkdir -- "$baseline"
    git archive "$baseline_commit" | tar -xf - -C "$baseline"
    git rev-parse "$baseline_commit" > "$output/baseline-commit.txt"

    if command -v scons >/dev/null; then
        scons_command=("$(command -v scons)")
    else
        scons_command=("$python" -m SCons)
    fi
    (
        cd "$baseline"
        export USERNAME="${USER:-sweet}_sweet_${run_id}_baseline"
        export MULE_SOFTWARE_ROOT_DIR="$PWD"
        export PYTHONPATH="$PWD/mule/python${PYTHONPATH:+:$PYTHONPATH}"
        "${scons_command[@]}" --program=programs/PDE_SWESphere2D --sphere2d-gpu=enable \
            --threading=off --rexi-thread-parallel-sum=disable \
            --parallel-sdc-par-model=off
    ) 2>&1 | tee "$output/build-baseline.log"
    built="$(awk '/^Building executable:/{name=$3} END{print name}' "$output/build-baseline.log")"
    OLD_GPU="$baseline/build/$built"
fi

if [[ ! -f "$OLD_GPU" || ! -x "$OLD_GPU" ]]; then
    echo "GPU reference executable not found: $OLD_GPU" >&2
    exit 1
fi
export USERNAME="${USER:-sweet}_sweet_${run_id}_current"

bash "$script_dir/run.sh" \
    --benchmarks gaussian_bump_phi_pint galewsky \
    --gpu-reference "$OLD_GPU" --tolerances "$tolerances" \
    --modes 32 --profile-modes 32 --nsys "${NSYS:-nsys}" \
    --dt 1 --steps 100 --warmups 1 --repeats 3 \
    --timeout 7200 --build-timeout 7200 --out "$output/pilot"

bash "$script_dir/run_thesis.sh" "$tolerances" "$output/full" \
    --gpu-reference "$OLD_GPU" --nsys "${NSYS:-nsys}"

printf 'Results saved to %s\n' "$output"
