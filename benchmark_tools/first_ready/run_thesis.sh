#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
tolerances="${1:?Usage: bash run_thesis.sh TOLERANCES_JSON NEW_OUTPUT_DIR [--gpu-reference PATH] [--dry-run]}"
output="${2:?Provide a new output directory}"
shift 2

modes=(32 64 128 256 512)
exec bash "$script_dir/run.sh" \
    --out "$output" --tolerances "$tolerances" \
    --benchmarks gaussian_bump_phi_pint galewsky \
    --modes "${modes[@]}" --profile-modes "${modes[@]}" \
    --dt 1 --steps 1000 --warmups 2 --repeats 10 \
    --timeout 7200 --build-timeout 7200 "$@"
