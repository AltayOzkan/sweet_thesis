#!/usr/bin/env python3
"""Run SWEET CPU/GPU trials with comparable CSV results (Python standard library)."""
import argparse
import csv
import hashlib
from itertools import combinations, permutations
import json
import math
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import statistics
import subprocess
import time

BENCHMARKS = ('galewsky', 'gaussian_bump_phi_pint', 'gaussian_bump')
DEFAULT_METHOD = 'ERK(ln,order=2)'
NSYS_REPORTS = 'cuda_api_sum,cuda_gpu_kern_sum,cuda_gpu_mem_time_sum,cuda_gpu_mem_size_sum'


def simulation_command(binary, benchmark, method, modes, dt, steps, checks):
    return [str(binary), f'--benchmark-name={benchmark}', f'--timestepping-method={method}',
            f'-M={modes}', f'-N={3*modes},{3*modes//2}', f'--dt={dt:.17g}',
            f'-T={steps}', f'-t={steps*dt:.17g}', f'--instability-checks={checks}']


def check_completed(log, steps):
    output = log.read_text(errors='replace')
    count = re.search(r'\[MULE\] shackTimestepControl[.]currentTimestepNr:\s*(\d+)', output)
    if 'TIMESTEPPING FINISHED' not in output or not count or int(count[1]) != steps:
        raise RuntimeError(f'Simulation did not complete {steps} steps: {log}')
    return output


def profile(nsys, cmd, directory, env, timeout, steps):
    directory.mkdir(parents=True)
    prefix = directory / 'trace'
    capture = [nsys, 'profile', '--trace=cuda,nvtx,osrt', '--sample=none',
               '--cpuctxsw=none', '--output', str(prefix), *cmd]
    (directory / 'command.txt').write_text(shlex.join(capture) + '\n')
    log = directory / 'run.log'
    with log.open('w') as stream:
        subprocess.run(capture, env=env, cwd=directory, stdout=stream,
                       stderr=subprocess.STDOUT, timeout=timeout, check=True)
    check_completed(log, steps)
    report = prefix.with_suffix('.nsys-rep')
    if not report.is_file() or report.stat().st_size == 0:
        raw = prefix.with_suffix('.qdstrm')
        if raw.is_file() and raw.stat().st_size > 0:
            print(f'Raw Nsight capture saved for offline import: {raw}', flush=True)
            return raw
        raise RuntimeError(f'Nsight Systems did not create a report: {log}')
    with (directory / 'stats.txt').open('w') as stream:
        subprocess.run([nsys, 'stats', '--report', NSYS_REPORTS, str(report)],
                       env=env, cwd=directory, stdout=stream, stderr=subprocess.STDOUT,
                       timeout=timeout, check=True)
    return report


def write_csv(path, rows):
    if not rows:
        return
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cpu', required=True, type=Path)
    p.add_argument('--gpu', type=Path, help='Omit for CPU-only measurements')
    p.add_argument('--gpu-reuse', type=Path,
                   help='GPU with persistent buffers; --gpu must be the pre-change reference')
    p.add_argument('--benchmark', choices=BENCHMARKS, default='galewsky')
    p.add_argument('--method', default=DEFAULT_METHOD)
    p.add_argument('--profile-modes', nargs='+', type=int, default=[],
                   help='Collect separate Nsight Systems reports for these timed GPU resolutions')
    p.add_argument('--nsys', default='nsys', help='Nsight Systems CLI executable or path')
    p.add_argument('--modes', nargs='+', type=int, default=[32, 64, 128])
    p.add_argument('--steps', type=int, default=300)
    p.add_argument('--dt', type=float, default=5)
    p.add_argument('--repeats', type=int, default=5)
    p.add_argument('--warmups', type=int, default=1)
    p.add_argument('--checks', type=int, choices=[0, 1], default=1)
    p.add_argument('--threads', type=int, default=1)
    p.add_argument('--timeout', type=float, default=1800, help='Seconds per subprocess')
    p.add_argument('--dry-run', action='store_true', help='Write plan without running binaries')
    p.add_argument('--out', type=Path)
    a = p.parse_args()
    if (min(a.steps, a.repeats, a.threads, *a.modes) < 1 or a.warmups < 0
            or not math.isfinite(a.dt) or a.dt <= 0
            or not math.isfinite(a.timeout) or a.timeout <= 0
            or not math.isfinite(a.steps * a.dt)):
        p.error('Positive finite steps, repeats, threads, modes, dt and timeout required; warmups >= 0')
    if any(m < 8 or m % 8 for m in a.modes):
        p.error('Mode counts must be multiples of eight and >= 8')
    if len(set(a.modes)) != len(a.modes):
        p.error('Duplicate modes are not allowed')
    if len(set(a.profile_modes)) != len(a.profile_modes) or not set(a.profile_modes) <= set(a.modes):
        p.error('--profile-modes must be a unique subset of --modes')
    if a.profile_modes and not a.gpu:
        p.error('--profile-modes requires a GPU executable')
    nsys = None
    binaries = {'cpu': a.cpu.resolve()}
    if a.gpu:
        binaries['gpu'] = a.gpu.resolve()
    if a.gpu_reuse:
        if not a.gpu:
            p.error('--gpu-reuse requires --gpu (the GPU reference)')
        binaries['gpu_reuse'] = a.gpu_reuse.resolve()
    for left, right in combinations(binaries.values(), 2):
        if left == right or (left.exists() and right.exists() and left.samefile(right)):
            p.error('Each measured variant must be a different executable')
    if not a.dry_run:
        if a.profile_modes:
            path = shutil.which(a.nsys)
            if not path:
                p.error(f'Nsight Systems executable not found: {a.nsys}')
            nsys = str(Path(path).resolve())
        for binary in binaries.values():
            if not binary.is_file() or not os.access(binary, os.X_OK):
                p.error(f'Executable not found: {binary}')
    root = (a.out or Path('sweet-perf-' + time.strftime('%Y%m%d-%H%M%S'))).resolve()
    root.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, OMP_NUM_THREADS=str(a.threads), OMP_DYNAMIC='FALSE')
    metadata = {'arguments': vars(a), 'platform': platform.platform(),
                'hostname': platform.node(), 'machine': platform.machine(),
                'processor': platform.processor(), 'python': platform.python_version(),
                'binaries': binaries, 'binary_sha256': {},
                'gpu_execution_verified': False,
                'gpu_verification_note': 'Backend labels are requested paths, not proof of GPU execution.',
                'environment': {k: env.get(k) for k in ('CUDA_VISIBLE_DEVICES',
                    'OMP_NUM_THREADS', 'OMP_DYNAMIC', 'OMP_PROC_BIND', 'OMP_PLACES')}}
    if not a.dry_run:
        metadata['binary_sha256'] = {k: digest(v) for k, v in binaries.items()}
        try:
            info = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=10)
            (root / 'nvidia-smi.txt').write_text(info.stdout + info.stderr)
        except (OSError, subprocess.TimeoutExpired) as exc:
            (root / 'nvidia-smi.txt').write_text(str(exc) + '\n')
    (root / 'metadata.json').write_text(json.dumps(metadata, indent=2, default=str) + '\n')

    def command(kind, m):
        return simulation_command(binaries[kind], a.benchmark, a.method, m, a.dt, a.steps,
                                  a.checks) + ['-o=-1', '--output-file-name=-', '-v=0']

    orders = list(permutations(binaries))
    plan = []
    for m in a.modes:
        for phase, count in [('warmup', a.warmups), ('measured', a.repeats)]:
            for trial in range(1, count + 1):
                order = orders[(trial - 1) % len(orders)]
                for kind in order:
                    plan.append({'benchmark': a.benchmark, 'method': a.method,
                                 'backend': kind, 'modes': m, 'phase': phase, 'trial': trial,
                                 'steps': a.steps, 'dt_s': a.dt, 'simulated_s': a.steps * a.dt,
                                 'threads': a.threads, 'checks': a.checks,
                                 'command': shlex.join(command(kind, m))})
    write_csv(root / 'plan.csv', plan)
    profiles = [(m, kind) for m in a.profile_modes for kind in binaries if kind != 'cpu']
    write_csv(root / 'profile-plan.csv', [{'benchmark': a.benchmark, 'method': a.method,
                  'modes': m, 'backend': kind, 'command': shlex.join(command(kind, m))}
                  for m, kind in profiles])
    if a.dry_run:
        print(f'Plan only; no measurements: {root}')
        return
    rows = []

    def run(item):
        kind, m, trial, phase = (item[k] for k in ('backend', 'modes', 'trial', 'phase'))
        directory = root / f'M{m}' / f'{kind}-{phase}-{trial}'
        directory.mkdir(parents=True)
        cmd = command(kind, m)
        print(f'M={m} {kind} {phase} {trial}', flush=True)
        (directory / 'command.txt').write_text(shlex.join(cmd) + '\n')
        start = time.perf_counter()
        with (directory / 'run.log').open('w') as log:
            result = subprocess.run(cmd, cwd=directory, env=env, stdout=log,
                                    stderr=subprocess.STDOUT, timeout=a.timeout)
        wall = time.perf_counter() - start
        if result.returncode:
            raise RuntimeError(f'Run failed; inspect {directory / "run.log"}')
        output = check_completed(directory / 'run.log', a.steps)

        def metric(name):
            match = re.search(r'simulation_benchmark_timings\.' + re.escape(name)
                              + r':\s*([0-9.eE+\-]+)', output)
            if not match:
                raise RuntimeError(f'Missing timer {name}; inspect {directory / "run.log"}')
            value = float(match.group(1))
            if not math.isfinite(value) or value < 0:
                raise RuntimeError(f'Invalid timer {name}')
            return value

        seconds = metric('main_timestepping')
        if seconds <= 0:
            raise RuntimeError('Timer resolution insufficient; increase --steps')
        return {k: v for k, v in item.items() if k != 'command'} | {
            'setup_s': metric('main_setup'), 'timestepping_s': seconds,
            'ms_per_step': seconds * 1000 / a.steps, 'steps_per_s': a.steps / seconds,
            'dof_iterations_per_s': m*m*a.steps / seconds,
            'wall_s': wall}

    try:
        for item in plan:
            rows.append(run(item))
            write_csv(root / 'trials.csv', rows)
            measured = [r for r in rows if r['phase'] == 'measured']
            write_csv(root / 'results.csv', measured)
            (root / 'results.json').write_text(json.dumps(measured, indent=2) + '\n')
    except Exception as exc:
        (root / 'FAILED.txt').write_text(str(exc) + '\n')
        raise

    summary = []
    for m in a.modes:
        entry = {'benchmark': a.benchmark, 'method': a.method, 'modes': m, 'steps': a.steps,
                 'dt_s': a.dt, 'repeats': a.repeats}
        medians = {}
        for kind in binaries:
            samples = [r for r in rows if r['phase'] == 'measured'
                       and r['modes'] == m and r['backend'] == kind]
            for metric in ('setup_s', 'timestepping_s', 'ms_per_step', 'wall_s', 'dof_iterations_per_s'):
                values = [r[metric] for r in samples]
                medians[kind, metric] = statistics.median(values)
                entry[f'{kind}_{metric}_median'] = statistics.median(values)
                entry[f'{kind}_{metric}_min'] = min(values)
                entry[f'{kind}_{metric}_max'] = max(values)
                entry[f'{kind}_{metric}_stdev'] = statistics.stdev(values) if len(values) > 1 else ''
        for metric in ('timestepping_s', 'wall_s'):
            entry[f'speedup_{metric}'] = (medians['cpu', metric] / medians['gpu', metric]
                                         if 'gpu' in binaries else '')
            if 'gpu_reuse' in binaries:
                for reference in ('cpu', 'gpu'):
                    entry[f'speedup_{reference}_over_gpu_reuse_{metric}'] = (
                        medians[reference, metric] / medians['gpu_reuse', metric])
        summary.append(entry)
    write_csv(root / 'summary.csv', summary)
    lines = ['M | CPU median ms/step | GPU median ms/step | CPU/GPU stepping | CPU/GPU wall']
    if 'gpu_reuse' in binaries:
        lines[0] += (' | GPU reuse median ms/step | CPU/GPU reuse stepping | CPU/GPU reuse wall'
                     ' | GPU/GPU reuse stepping | GPU/GPU reuse wall')
    for r in summary:
        gpu = f'{r["gpu_ms_per_step_median"]:.6f}' if 'gpu' in binaries else 'N/A'
        speed = f'{r["speedup_timestepping_s"]:.3f}' if 'gpu' in binaries else 'N/A'
        wall = f'{r["speedup_wall_s"]:.3f}' if 'gpu' in binaries else 'N/A'
        lines.append(f'{r["modes"]} | {r["cpu_ms_per_step_median"]:.6f} | {gpu} | {speed} | {wall}')
        if 'gpu_reuse' in binaries:
            lines[-1] += f' | {r["gpu_reuse_ms_per_step_median"]:.6f}'
            for reference in ('cpu', 'gpu'):
                for metric in ('timestepping_s', 'wall_s'):
                    lines[-1] += f' | {r[f"speedup_{reference}_over_gpu_reuse_{metric}"]:.3f}'
    report = '\n'.join(lines) + '\n'
    (root / 'summary.txt').write_text(report)
    print(report + f'Logs: {root}')
    try:
        if profiles:
            with (root / 'nsys-version.txt').open('w') as stream:
                subprocess.run([nsys, '--version'], env=env, stdout=stream,
                               stderr=subprocess.STDOUT, timeout=30, check=True)
        for m, kind in profiles:
            print(f'Profiling {a.benchmark} M={m} {kind}', flush=True)
            artifact = profile(nsys, command(kind, m), root / 'profiles' / f'M{m}' / kind,
                               env, a.timeout, a.steps)
            if artifact.suffix == '.qdstrm':
                with (root / 'PROFILES_PENDING_IMPORT.txt').open('a') as stream:
                    stream.write(str(artifact.relative_to(root)) + '\n')
    except Exception as exc:
        (root / 'FAILED.txt').write_text(f'Profiling failed: {exc}\n')
        raise


if __name__ == '__main__':
    main()
