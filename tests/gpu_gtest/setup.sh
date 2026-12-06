#!/usr/bin/env bash
set -euo pipefail
suite_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$suite_dir"
preset="${1:-cpu}"
if [[ $# -gt 1 || ! "$preset" =~ ^(cpu|cuda|cpu-asan)$ ]]; then
    printf 'Usage: bash setup.sh [cpu|cuda|cpu-asan]\n' >&2
    exit 2
fi
export SWEET_DEPS_DIR="${SWEET_DEPS_DIR:-${MULE_LOCAL_SOFTWARE_ENV_DIR:-}}"
if [[ -z "$SWEET_DEPS_DIR" ]]; then
    printf 'Set SWEET_DEPS_DIR to the SHTns/FFTW installation prefix.\n' >&2
    exit 2
fi
cmake --preset "$preset"
cmake --build --preset "$preset"
"${PYTHON:-python3}" -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
printf '\nC++: ctest --preset %s\nPython: .venv/bin/python -m pytest\n' "$preset"
