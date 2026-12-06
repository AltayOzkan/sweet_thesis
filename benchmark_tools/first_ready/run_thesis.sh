#!/usr/bin/env bash
set -euo pipefail
script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
tolerances="${1:?Usage: bash run_thesis.sh TOLERANCES_JSON NEW_OUTPUT_DIR}"
output="${2:?Provide a new output directory}"
[[ -f "$tolerances" ]] || { echo "Tolerance file not found: $tolerances" >&2; exit 2; }
mkdir -p "$(dirname -- "$output")"
mkdir "$output"
printf 'modes,status,result_directory\n' > "$output/status.csv"
cat > "$output/experiment.txt" <<'PLAN'
Resolution sweep: 32, 64, 128, 256, 512 modes per direction.
Physical grid: 3M longitude x 3M/2 latitude points.
Galewsky; ERK(ln,order=2); dt=1 second; 1000 steps; final time=1000 seconds.
Two independent-process warmups and ten measured repetitions per backend.
Single CPU thread; CPU and GPU paths on the same host.
These settings require stability and tolerance validation on the target system.
PLAN
failed=0
for modes in 32 64 128 256 512; do
    destination="$output/M$modes"
    printf '\nStarting M=%s; results: %s\n' "$modes" "$destination"
    if bash "$script_dir/run.sh" \
        --out "$destination" --tolerances "$tolerances" \
        --modes "$modes" --dt 1 --steps 1000 --warmups 2 --repeats 10 \
        --timeout 7200 --build-timeout 7200 2>&1 | tee "$output/M$modes.console.log"; then
        printf '%s,complete,%s\n' "$modes" "$destination" >> "$output/status.csv"
    else
        printf '%s,failed,%s\n' "$modes" "$destination" >> "$output/status.csv"
        failed=1
    fi
done
printf '\nSweep finished. Status: %s/status.csv\n' "$output"
exit "$failed"
