#! /usr/bin/env python3
"""
Strong scaling test for the IMEX reference solution
"""
import multiprocessing

from mule.JobGeneration import JobGeneration
from mule.JobParallelizationDimOptions import JobParallelizationDimOptions

p = JobGeneration()
verbose = True

tsStrings = {
    'IMEX-o2': 'SS(IRK(lg,order=2),ERK(ADDT(lc,n),order=2),order=2)',
    'ERK4': 'ERK(ln,order=4)',
}

p.unique_id_filter = [
    'compile',
    'runtime.timestep_size',
    'runtime.disc_space',
    'parallelization.cores_per_rank',
    'parallelization.threads_per_rank',
    'parallelization.mpi_ranks',
    #'runtime.timestepping_method',
    'runtime.benchmark.galewsky_params']

# Main parameters
nPointsSpace = 512
dt = 128/nPointsSpace*300.0
nSteps = 50
nProcSpace = [1, 2]
nProcMax = multiprocessing.cpu_count()
while nProcSpace[-1]*2 <= nProcMax:
    nProcSpace += [nProcSpace[-1]*2]

# Compilation settings
p.compile.program = 'programs/PDE_SWESphere2D'
p.compile.mode = 'release'
p.compile.benchmark_timings = "enable"

p.compile.cart2d_spectral_space = "enable"
p.compile.cart2d_spectral_dealiasing = "disable"
p.compile.sphere2d_spectral_space = "enable"
p.compile.sphere2d_spectral_dealiasing = "enable"

p.compile.threading = 'omp'
p.compile.parallel_sdc_par_model = 'omp'

p.compilecommand_in_jobscript = False


# Runtime settings
p.runtime.space_res_spectral = nPointsSpace

p.runtime.benchmark_name = "galewsky"
p.runtime.timestep_size = dt
p.runtime.max_simulation_time = nSteps*dt

p.runtime.verbosity = 0
p.runtime.instability_checks = 0
p.runtime.viscosity = 0.0

# Parallelization settings
p.parallelization.core_oversubscription = False
p.parallelization.core_affinity = 'compact'

if __name__ == "__main__":

    for name, ts in tsStrings.items():

        p.runtime.timestepping_method = ts

        for nS in nProcSpace:

            # SPACE parallelization
            pspace = JobParallelizationDimOptions('space')
            pspace.num_cores_per_rank = nS
            pspace.num_threads_per_rank = nS
            pspace.num_ranks = 1
            pspace.threading = nS > 1

            # Temporary solution
            p.runtime.sh_setup_num_threads = nS

            # Setup parallelization
            p.setup_parallelization([pspace])

            if verbose:
                pspace.print()
                p.parallelization.print()

            p.parallelization.max_wallclock_seconds = 60*60*2

            p.parallelization.init_phase = True
            p.parallelization.nProc = nS
            p.parallelization.method = name
            p.parallelization.init_phase = False

            p.gen_jobscript_directory()

    p.write_compilecommands()
