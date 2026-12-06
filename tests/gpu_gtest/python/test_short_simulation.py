"""Run CPU/CUDA binaries once and compare their final Galewsky fields.

This harness checks numerical agreement; it does not prove GPU execution.
See README.txt for binary paths and per-field tolerance configuration.
"""
import json
import math
import os
from pathlib import Path
import re
import subprocess

import pytest

FIELDS = ("phi_pert", "vrt", "div")
FINAL_TIME = 60.0
GRID_SHAPE = (96, 48)  # longitude, latitude; nlat is divisible by four.
pytestmark = pytest.mark.gpu


def _binary(variable):
    value = os.environ.get(variable)
    if not value:
        pytest.fail(f"Set {variable} to an absolute SWEET binary path")
    path = Path(value).expanduser()
    if not path.is_absolute() or not path.is_file() or not os.access(path, os.X_OK):
        pytest.fail(f"{variable} must be an absolute executable file: {value}")
    return path.resolve()


def _tolerances():
    raw = os.environ.get("SWEET_TEST_TOLERANCES")
    if not raw:
        pytest.fail("Set SWEET_TEST_TOLERANCES JSON with atol/rtol for phi_pert, vrt and div")
    try:
        values = json.loads(raw)
        result = {}
        for field in FIELDS:
            pair = values[field]
            atol, rtol = pair["atol"], pair["rtol"]
            if any(isinstance(v, bool) or not isinstance(v, (int, float))
                   or not math.isfinite(v) or v < 0 for v in (atol, rtol)):
                raise ValueError(f"Invalid tolerances for {field}")
            result[field] = (float(atol), float(rtol))
        return result
    except (ValueError, KeyError, TypeError, OverflowError) as error:
        pytest.fail(f"Invalid SWEET_TEST_TOLERANCES: {error}")


def _run(binary, directory, timeout):
    directory.mkdir()
    command = [str(binary), "--benchmark-name=galewsky",
               "--timestepping-method=ERK(ln,order=2)", "-M=32",
               f"-N={GRID_SHAPE[0]},{GRID_SHAPE[1]}", "--dt=30",
               "-T=2", "-t=60", "-o=60", "--output-file-mode=csv",
               "--output-file-name=output_%s_t%020.8f.csv",
               "--output-time-scale=1", "--instability-checks=1"]
    environment = dict(os.environ, OMP_NUM_THREADS="1", OMP_DYNAMIC="FALSE")
    log_path = directory / "run.log"
    with log_path.open("w", encoding="utf-8") as log:
        try:
            subprocess.run(command, cwd=directory, env=environment, shell=False,
                           check=True, timeout=timeout, stdout=log, stderr=subprocess.STDOUT)
        except (OSError, subprocess.SubprocessError) as error:
            pytest.fail(f"SWEET execution failed: {error}; log: {log_path}")


def _final_output(directory, field):
    matches = []
    for path in directory.glob(f"output_prog_{field}_t*.csv"):
        match = re.search(r"_t([0-9]+(?:[.][0-9]+)?)[.]csv$", path.name)
        if match and math.isclose(float(match[1]), FINAL_TIME, rel_tol=0, abs_tol=1e-8):
            matches.append(path)
    if len(matches) != 1:
        pytest.fail(f"Expected exactly one {field} output at t={FINAL_TIME} in {directory}; "
                    f"found {len(matches)}")
    return matches[0]


def _load_grid(path):
    """Read SWEET whitespace CSV, keeping longitude/latitude headers separate."""
    try:
        with path.open(encoding="utf-8") as stream:
            rows = [[float(v) for v in line.split()] for line in stream
                    if line.strip() and not line.lstrip().startswith("#")]
    except (OSError, ValueError) as error:
        pytest.fail(f"Cannot read grid {path}: {error}")
    if len(rows) < 2 or len(rows[0]) < 2:
        pytest.fail(f"Empty grid: {path}")
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        pytest.fail(f"Nonrectangular grid: {path}")
    if any(not math.isfinite(v) for row in rows for v in row):
        pytest.fail(f"Nonfinite grid value: {path}")
    return (rows[0][1:], [row[0] for row in rows[1:]],
            [v for row in rows[1:] for v in row[1:]])


def _compare(cpu_path, gpu_path, atol, rtol, expected_shape=None):
    x, y, cpu = _load_grid(cpu_path)
    gx, gy, gpu = _load_grid(gpu_path)
    if expected_shape is not None:
        assert (len(x), len(y)) == expected_shape, f"Unexpected CPU grid shape: {cpu_path}"
        assert (len(gx), len(gy)) == expected_shape, f"Unexpected GPU grid shape: {gpu_path}"
    assert x == gx and y == gy, f"Grid coordinates differ: {cpu_path} / {gpu_path}"
    assert len(cpu) == len(gpu), "Field sizes differ"
    errors = [abs(c - g) for c, g in zip(cpu, gpu)]
    failures = sum(not math.isfinite(error) or error > atol + rtol * abs(c)
                   for c, error in zip(cpu, errors))
    assert failures == 0, (f"{cpu_path.name}: {failures}/{len(cpu)} points outside tolerance; "
                           f"max_abs_error={max(errors):.8g}, atol={atol}, rtol={rtol}")


@pytest.fixture(scope="session")
def short_simulation(tmp_path_factory):
    cpu = _binary("SWEET_CPU_BINARY")
    gpu = _binary("SWEET_GPU_BINARY")
    if cpu.samefile(gpu):
        pytest.fail("CPU and GPU paths resolve to the same executable")
    tolerances = _tolerances()
    try:
        timeout = float(os.environ.get("SWEET_TEST_TIMEOUT", "120"))
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be finite and positive")
    except ValueError as error:
        pytest.fail(f"Invalid SWEET_TEST_TIMEOUT: {error}")
    root = tmp_path_factory.mktemp("sweet_cpu_gpu")
    cpu_dir, gpu_dir = root / "cpu", root / "gpu"
    _run(cpu, cpu_dir, timeout)
    _run(gpu, gpu_dir, timeout)
    return cpu_dir, gpu_dir, tolerances


@pytest.mark.parametrize("field", FIELDS)
def test_short_simulation_cpu_gpu_agreement(short_simulation, field):
    """Compare phi_pert, vrt and div at t=60 on identical grids."""
    cpu_dir, gpu_dir, tolerances = short_simulation
    _compare(_final_output(cpu_dir, field), _final_output(gpu_dir, field),
             *tolerances[field], expected_shape=GRID_SHAPE)
