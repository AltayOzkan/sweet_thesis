"""Regression checks for the CSV parser and simulation comparison harness."""
import json
from pathlib import Path
import subprocess

import pytest
import test_short_simulation as simulation


@pytest.fixture
def grids(tmp_path):
    cpu, gpu = tmp_path / "cpu.csv", tmp_path / "gpu.csv"
    data = "# SWEET grid\n0 0 180\n-45 2 3\n45 4 5\n"
    cpu.write_text(data)
    gpu.write_text(data)
    return cpu, gpu


def test_equal_grids_pass(grids):
    simulation._compare(*grids, 0, 0, expected_shape=(2, 2))


def test_parser_separates_coordinates(grids):
    assert simulation._load_grid(grids[0]) == ([0.0, 180.0], [-45.0, 45.0], [2.0, 3.0, 4.0, 5.0])


@pytest.mark.parametrize("data", ["", "# comment only\n", "0 1\n", "0 1 2\n0 3\n", "0 1\n0 nan\n", "0 1\n0 inf\n", "0 1\n0 text\n"])
def test_invalid_grid_rejected(tmp_path, data):
    path = tmp_path / "bad.csv"
    path.write_text(data)
    with pytest.raises(pytest.fail.Exception):
        simulation._load_grid(path)


def test_numerical_mismatch_fails(grids):
    cpu, gpu = grids
    gpu.write_text("0 0 180\n-45 20 3\n45 4 5\n")
    with pytest.raises(AssertionError, match="outside tolerance"):
        simulation._compare(cpu, gpu, 0, 0)


def test_coordinate_mismatch_fails(grids):
    cpu, gpu = grids
    gpu.write_text("0 0 90\n-45 2 3\n45 4 5\n")
    with pytest.raises(AssertionError, match="coordinates differ"):
        simulation._compare(cpu, gpu, 0, 0)


def test_unexpected_shape_fails(grids):
    with pytest.raises(AssertionError, match="Unexpected CPU grid shape"):
        simulation._compare(*grids, 0, 0, expected_shape=(96, 48))


def test_absolute_tolerance_accepts_boundary(grids):
    cpu, gpu = grids
    cpu.write_text("0 0\n0 0\n")
    gpu.write_text("0 0\n0 0.125\n")
    simulation._compare(cpu, gpu, 0.125, 0)
    with pytest.raises(AssertionError, match="outside tolerance"):
        simulation._compare(cpu, gpu, 0.124, 0)


def test_relative_tolerance_uses_cpu_reference(grids):
    cpu, gpu = grids
    cpu.write_text("0 0\n0 8\n")
    gpu.write_text("0 0\n0 9\n")
    simulation._compare(cpu, gpu, 0, 0.125)
    with pytest.raises(AssertionError, match="outside tolerance"):
        simulation._compare(cpu, gpu, 0, 0.124)


def test_only_final_time_selected(tmp_path):
    (tmp_path / "output_prog_vrt_t0.csv").touch()
    final = tmp_path / "output_prog_vrt_t60.00000000.csv"
    final.touch()
    assert simulation._final_output(tmp_path, "vrt") == final


def test_missing_final_time_fails(tmp_path):
    (tmp_path / "output_prog_vrt_t0.csv").touch()
    with pytest.raises(pytest.fail.Exception, match="Expected exactly one"):
        simulation._final_output(tmp_path, "vrt")


def test_duplicate_final_time_fails(tmp_path):
    (tmp_path / "output_prog_vrt_t60.csv").touch()
    (tmp_path / "output_prog_vrt_t060.0.csv").touch()
    with pytest.raises(pytest.fail.Exception, match="Expected exactly one"):
        simulation._final_output(tmp_path, "vrt")


@pytest.mark.parametrize("value", [-1, True, "1e-10", float("nan"), float("inf")])
def test_invalid_tolerance_rejected(monkeypatch, value):
    data = {field: {"atol": value, "rtol": 0} for field in simulation.FIELDS}
    monkeypatch.setenv("SWEET_TEST_TOLERANCES", json.dumps(data))
    with pytest.raises(pytest.fail.Exception, match="Invalid SWEET_TEST_TOLERANCES"):
        simulation._tolerances()


def test_missing_tolerances_rejected(monkeypatch):
    monkeypatch.delenv("SWEET_TEST_TOLERANCES", raising=False)
    with pytest.raises(pytest.fail.Exception, match="Set SWEET_TEST_TOLERANCES"):
        simulation._tolerances()


def test_valid_tolerances_loaded(monkeypatch):
    data = {field: {"atol": 1e-12, "rtol": 1e-10} for field in simulation.FIELDS}
    monkeypatch.setenv("SWEET_TEST_TOLERANCES", json.dumps(data))
    assert simulation._tolerances() == {field: (1e-12, 1e-10) for field in simulation.FIELDS}


def test_missing_binary_fails(monkeypatch):
    monkeypatch.delenv("SWEET_CPU_BINARY", raising=False)
    with pytest.raises(pytest.fail.Exception, match="Set SWEET_CPU_BINARY"):
        simulation._binary("SWEET_CPU_BINARY")


def test_invalid_binary_fails(monkeypatch, tmp_path):
    monkeypatch.setenv("SWEET_CPU_BINARY", str(tmp_path / "missing"))
    with pytest.raises(pytest.fail.Exception, match="absolute executable"):
        simulation._binary("SWEET_CPU_BINARY")


@pytest.mark.parametrize("error", [subprocess.CalledProcessError(1, "sweet"), subprocess.TimeoutExpired("sweet", 0.01)])
def test_failed_simulation_reports_log(monkeypatch, tmp_path, error):
    def fail(*args, **kwargs):
        raise error
    monkeypatch.setattr(simulation.subprocess, "run", fail)
    with pytest.raises(pytest.fail.Exception, match="log:"):
        simulation._run(Path("/unused/sweet"), tmp_path / "run", 0.01)


def test_simulation_arguments_are_explicit(monkeypatch, tmp_path):
    calls = []
    def capture(command, **kwargs):
        calls.append((command, kwargs))
    monkeypatch.setattr(simulation.subprocess, "run", capture)
    simulation._run(Path("/unused/sweet"), tmp_path / "run", 10)
    command, options = calls[0]
    for value in ("-M=32", "-N=96,48", "--dt=30", "-T=2", "-t=60", "-o=60", "--output-file-mode=csv"):
        assert value in command
    assert options["shell"] is False
    assert options["check"] is True
    assert options["timeout"] == 10
    assert options["env"]["OMP_NUM_THREADS"] == "1"
