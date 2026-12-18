#!/usr/bin/env python3
"""Build the current server sources, validate CPU/GPU output, and measure it."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys

import measure

FIELDS = ('phi_pert', 'vrt', 'div')


def load_grid(path):
    with path.open() as stream:
        rows = [[float(v) for v in line.split()] for line in stream
                if line.strip() and not line.lstrip().startswith('#')]
    if len(rows) < 2 or len(rows[0]) < 2:
        raise ValueError(f'Empty grid: {path}')
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError(f'Nonrectangular grid: {path}')
    if any(not math.isfinite(v) for row in rows for v in row):
        raise ValueError(f'Nonfinite data: {path}')
    return rows[0][1:], [r[0] for r in rows[1:]], [v for r in rows[1:] for v in r[1:]]


def compare(cpu, gpu, shape, atol, rtol):
    x, y, reference = load_grid(cpu)
    gx, gy, result = load_grid(gpu)
    if (len(x), len(y)) != shape or x != gx or y != gy:
        raise ValueError('CPU/GPU grid coordinates or expected dimensions differ')
    errors = [abs(c-g) for c, g in zip(reference, result)]
    norm = math.hypot(*reference)
    error_norm = math.hypot(*errors)
    failed = sum(not math.isfinite(e) or e > atol + rtol*abs(c)
                 for c, e in zip(reference, errors))
    return dict(points=len(reference), max_abs_error=max(errors),
                rmse=error_norm/math.sqrt(len(errors)),
                relative_l2=error_norm/norm if norm else (0 if error_norm == 0 else 'undefined'),
                atol=atol, rtol=rtol, failed_points=failed, passed=failed == 0)


def tolerances(path):
    data = json.loads(path.read_text())
    result = {}
    for field in FIELDS:
        pair = data[field]
        for name in ('atol', 'rtol'):
            value = pair[name]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                raise ValueError(f'{field}.{name} must be finite and nonnegative')
        result[field] = pair
    return result


def run(command, cwd, env, log, timeout):
    with log.open('w') as stream:
        subprocess.run([str(x) for x in command], cwd=cwd, env=env, stdout=stream,
                       stderr=subprocess.STDOUT, check=True, timeout=timeout)


def final_file(directory, field, final_time):
    matches = []
    prefix = f'output_prog_{field}_t'
    for path in directory.glob(prefix + '*.csv'):
        try:
            t = float(path.name[len(prefix):-4])
        except ValueError:
            continue
        if math.isclose(t, final_time, rel_tol=0, abs_tol=1e-8):
            matches.append(path)
    if len(matches) != 1:
        raise ValueError(f'Expected exactly one {field} final-time file in {directory}')
    return matches[0]


def resolve_scons():
    executable = shutil.which('scons')
    if executable:
        return [executable]
    command = [sys.executable, '-m', 'SCons']
    probe = subprocess.run(command + ['--version'], capture_output=True, text=True, timeout=15)
    if probe.returncode == 0:
        return command
    raise RuntimeError(
        'SCons is unavailable in PATH and in the active Python environment. '
        'Install it in a Python 3.11-3.14 virtual environment and select that '
        'interpreter with PYTHON=/path/to/venv/bin/python when running run.sh.')


def declared_binary(source, log):
    names = re.findall(r'Building executable:\s*(\S+)', log.read_text(errors='replace'))
    if names:
        candidate = source/'build'/names[-1]
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate.resolve()
    return None


def source_manifest(source):
    paths = [source/'SConstruct']
    for directory, suffixes in [('src', {'.hpp','.h','.cpp','.cu','.c'}), ('mule/python', {'.py'})]:
        paths.extend(p for p in (source/directory).rglob('*') if p.is_file() and p.suffix in suffixes)
    return {str(p.relative_to(source)): measure.digest(p) for p in sorted(paths)}


def run_case(root, benchmark, binaries, tol, a, env):
    rows = []
    for m in a.modes:
        directories = {}
        for backend, binary in binaries.items():
            directory = root/'accuracy'/f'M{m}'/backend
            directory.mkdir(parents=True)
            cmd = measure.simulation_command(binary, benchmark, a.method, m, a.dt, a.steps, 1)
            cmd += [f'-o={a.steps*a.dt:.17g}', '--output-file-mode=csv',
                    '--output-file-name=output_%s_t%020.8f.csv', '--output-time-scale=1']
            (directory/'command.json').write_text(json.dumps(cmd, indent=2)+'\n')
            print(f'Checking accuracy: {benchmark} M={m} {backend}', flush=True)
            run(cmd, directory, env, directory/'run.log', a.timeout)
            measure.check_completed(directory/'run.log', a.steps)
            directories[backend] = directory
        for field in FIELDS:
            c = final_file(directories['cpu'], field, a.steps*a.dt)
            for backend in binaries:
                if backend == 'cpu':
                    continue
                g = final_file(directories[backend], field, a.steps*a.dt)
                rows.append(dict(benchmark=benchmark, method=a.method, modes=m, field=field, backend=backend,
                                 **compare(c,g,(3*m,3*m//2),**tol[field])))
        measure.write_csv(root/'accuracy.csv', rows)
        if not all(row['passed'] for row in rows):
            raise RuntimeError('Accuracy check failed; timing phase was not started')
    measurement = [sys.executable, str(Path(__file__).with_name('measure.py')),
                   '--cpu',str(binaries['cpu']),'--gpu',str(binaries['gpu']), '--modes',*map(str,a.modes),
                   '--benchmark',benchmark,'--method='+a.method, '--dt',str(a.dt),'--steps',str(a.steps),'--repeats',str(a.repeats),
                   '--warmups',str(a.warmups),'--threads','1','--checks','1',
                   '--timeout',str(a.timeout),'--out',str(root/'performance')]
    if 'gpu_reuse' in binaries:
        measurement += ['--gpu-reuse', str(binaries['gpu_reuse'])]
    if a.profile_modes:
        measurement += ['--profile-modes', *map(str,a.profile_modes), '--nsys', a.nsys]
    subprocess.run(measurement, env=env, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', '--repo', dest='repo', type=Path, default=Path(__file__).resolve().parents[2], help='Current SWEET source directory')
    parser.add_argument('--deps', type=Path, default=os.environ.get('MULE_LOCAL_SOFTWARE_ENV_DIR'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--tolerances', type=Path)
    parser.add_argument('--gpu-reference', type=Path,
                        help='Pre-change GPU executable, saved outside the current build directory')
    parser.add_argument('--benchmarks', nargs='+', choices=measure.BENCHMARKS, default=['galewsky'])
    parser.add_argument('--method', default=measure.DEFAULT_METHOD)
    parser.add_argument('--profile-modes', nargs='+', type=int, default=[],
                        help='Capture separate Nsight Systems reports for these timed GPU resolutions')
    parser.add_argument('--nsys', default='nsys', help='Nsight Systems CLI executable or path')
    parser.add_argument('--modes', type=int, nargs='+', default=[32, 64, 128])
    parser.add_argument('--dt', type=float, default=5.0)
    parser.add_argument('--steps', type=int, default=300)
    parser.add_argument('--repeats', type=int, default=10)
    parser.add_argument('--warmups', type=int, default=1)
    parser.add_argument('--timeout', type=float, default=1800)
    parser.add_argument('--build-timeout', type=float, default=3600)
    parser.add_argument('--dry-run', action='store_true')
    a = parser.parse_args()
    if (not a.modes or len(set(a.modes)) != len(a.modes) or any(m < 8 or m % 8 for m in a.modes)
            or min(a.steps, a.repeats) <= 0 or a.warmups < 0
            or any(not math.isfinite(x) or x <= 0 for x in (a.dt, a.timeout, a.build_timeout))
            or not math.isfinite(a.dt*a.steps)):
        parser.error('Invalid modes, step count, repeats, warmups, or time limits')
    if not a.dry_run and (not a.deps or not a.tolerances):
        parser.error('--deps and --tolerances are required for an actual run')
    if len(set(a.benchmarks)) != len(a.benchmarks):
        parser.error('Benchmark names must be unique')
    if len(set(a.profile_modes)) != len(a.profile_modes) or not set(a.profile_modes) <= set(a.modes):
        parser.error('--profile-modes must be a unique subset of --modes')
    if a.profile_modes and not a.dry_run:
        path = shutil.which(a.nsys)
        if not path:
            parser.error(f'Nsight Systems executable not found: {a.nsys}')
        a.nsys = str(Path(path).resolve())
    tol = tolerances(a.tolerances) if a.tolerances else None
    repo = a.repo.resolve()
    if not (repo/'SConstruct').is_file():
        parser.error('Source directory must contain SWEET SConstruct')
    reference = a.gpu_reference.resolve() if a.gpu_reference else None
    if reference and reference.is_relative_to((repo/'build').resolve()):
        parser.error('Save --gpu-reference outside the current build directory before rebuilding')
    if reference and not a.dry_run and not (reference.is_file() and os.access(reference, os.X_OK)):
        parser.error(f'GPU reference executable not found: {reference}')
    root = a.out.resolve()
    root.mkdir(parents=True, exist_ok=False)
    (root/'request.json').write_text(json.dumps(dict(arguments=vars(a), source_root=str(repo),
        created_utc=datetime.now(timezone.utc).isoformat(), tolerance_policy=tol), indent=2, default=str)+'\n')
    if a.dry_run:
        variants = f'CPU, current GPU, reference GPU ({reference})' if reference else 'CPU and current GPU'
        (root/'plan.txt').write_text(f'Source: {repo}\nBenchmarks: {", ".join(a.benchmarks)}\n'
            f'Method: {a.method}\nModes: {a.modes}\nSteps: {a.steps}\ndt: {a.dt}\n'
            f'Measured repetitions: {a.repeats}\nWarmups: {a.warmups}\n'
            f'Correctness: {variants}; all modes, full measured horizon\n'
            f'Separate GPU profile modes: {a.profile_modes}\n')
        print(f'Plan written; no build or GPU execution: {root}')
        return
    try:
        source = repo
        manifest = source_manifest(source)
        reference_digest = measure.digest(reference) if reference else None
        (root/'source-manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
        env = dict(os.environ, MULE_SOFTWARE_ROOT_DIR=str(source),
                   MULE_LOCAL_SOFTWARE_ENV_DIR=str(a.deps.resolve()),
                   PYTHONPATH=str(source/'mule/python')+os.pathsep+os.environ.get('PYTHONPATH', ''),
                   OMP_NUM_THREADS='1', OMP_DYNAMIC='FALSE')
        scons = resolve_scons()
        binaries = {}
        build_commands = []
        for backend, flag in [('cpu', 'disable'), ('gpu', 'enable')]:
            cmd = scons + ['--program=programs/PDE_SWESphere2D', f'--sphere2d-gpu={flag}',
                   '--threading=off', '--rexi-thread-parallel-sum=disable', '--parallel-sdc-par-model=off']
            build_commands.append(cmd)
            print(f'Building {backend}: {source}', flush=True)
            run(cmd, source, env, root/f'build-{backend}.log', a.build_timeout)
            matches = [p for p in (source/'build/programs').glob('PDE_SWESphere2D_COMP*')
                       if p.is_file() and os.access(p, os.X_OK) and ('_spgpu' in p.name) == (backend == 'gpu')]
            declared = declared_binary(source, root/f'build-{backend}.log')
            if declared is not None:
                matches = [declared]
            if len(matches) != 1:
                raise RuntimeError(f'Ambiguous {backend} executable: {matches}')
            binaries[backend] = matches[0].resolve()
            regression_cmd = scons + ['--program=tests/core_sphere2d_backend', f'--sphere2d-gpu={flag}',
                              '--threading=off', '--rexi-thread-parallel-sum=disable', '--parallel-sdc-par-model=off']
            build_commands.append(regression_cmd)
            run(regression_cmd, source, env, root/f'build-regression-{backend}.log', a.build_timeout)
            checks = [p for p in (source/'build/tests').glob('core_sphere2d_backend_COMP*')
                      if p.is_file() and os.access(p, os.X_OK) and ('_spgpu' in p.name) == (backend == 'gpu')]
            declared = declared_binary(source, root/f'build-regression-{backend}.log')
            if declared is not None:
                checks = [declared]
            if len(checks) != 1:
                raise RuntimeError(f'Ambiguous {backend} regression executable: {checks}')
            run([checks[0].resolve()], source, env, root/f'regression-{backend}.log', a.timeout)
            if 'PASS:' not in (root/f'regression-{backend}.log').read_text():
                raise RuntimeError(f'Regression result missing for {backend}')
        if reference:
            if measure.digest(reference) != reference_digest:
                raise RuntimeError('GPU reference changed during the build')
            binaries['gpu_reuse'] = binaries['gpu']
            binaries['gpu'] = reference
        (root/'build-commands.json').write_text(json.dumps(build_commands, indent=2)+'\n')
        (root/'build-environment.json').write_text(json.dumps({k: env.get(k) for k in (
            'CC','CXX','MULE_CXX_COMPILER','MULE_FC_COMPILER','CUDA_PATH','CUDA_VISIBLE_DEVICES',
            'MULE_LOCAL_SOFTWARE_ENV_DIR','LD_LIBRARY_PATH','OMP_NUM_THREADS','OMP_DYNAMIC')}, indent=2)+'\n')
        for name, cmd in [('compiler', [env.get('CXX') or 'c++', '--version']),
                          ('cuda', ['nvcc', '--version']), ('gpu', ['nvidia-smi','-q']),
                          ('cpu', ['lscpu']), ('system', ['uname','-a'])]:
            try:
                info = subprocess.run(cmd, capture_output=True, text=True, timeout=15, env=env)
                (root/f'{name}-info.txt').write_text(info.stdout+info.stderr)
            except (OSError, subprocess.SubprocessError) as error:
                (root/f'{name}-info.txt').write_text(str(error)+'\n')
        for benchmark in a.benchmarks:
            case_root = root/benchmark if len(a.benchmarks) > 1 else root
            case_root.mkdir(exist_ok=True)
            run_case(case_root, benchmark, binaries, tol, a, env)
        if reference and measure.digest(reference) != reference_digest:
            raise RuntimeError('GPU reference changed during the benchmark')
        if source_manifest(source) != manifest:
            raise RuntimeError('Source files changed during the benchmark; results are not finalized')
        if any(root.rglob('PROFILES_PENDING_IMPORT.txt')):
            profile_note = ('Requested Nsight Systems captures collected. Raw files listed in '
                            'PROFILES_PENDING_IMPORT.txt require offline import before profiler analysis.\n')
        elif a.profile_modes:
            profile_note = 'Requested Nsight Systems reports collected. Inspect CUDA activity in the reports.\n'
        else:
            profile_note = 'GPU execution still requires independent profiler evidence.\n'
        (root/'COMPLETE.txt').write_text('Accuracy and requested timing trials completed.\n' + profile_note)
        print(f'Completed: {root}')
        for benchmark in a.benchmarks:
            case_root = root/benchmark if len(a.benchmarks) > 1 else root
            print(f'{benchmark} summary: {case_root / "performance/summary.csv"}')
    except BaseException as error:
        (root/'FAILED.txt').write_text(f'{type(error).__name__}: {error}\n')
        raise


if __name__ == '__main__':
    main()
