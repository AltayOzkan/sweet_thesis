#! /usr/bin/env python3
"""
Some first strong scaling tests for preliminary results
"""
import multiprocessing

from mule.JobGeneration import JobGeneration
from mule.JobParallelizationDimOptions import JobParallelizationDimOptions
from mule.sdc import getSDCSetup

p = JobGeneration()
verbose = True

p.unique_id_filter = [
    'compile',
    'runtime']

# Main parameters
nPointsSpace = 512
dt = 128/nPointsSpace*300.0
nSteps = 10

nProcSpace = [1, 2] # will be increased up the maximum number of cores
nProcMax = multiprocessing.cpu_count()
while nProcSpace[-1]*2 <= nProcMax:
    nProcSpace += [nProcSpace[-1]*2]
nProcTime = [1, 4]
spaceTimePar = {
    nT: [nS for nS in nProcSpace if nS*nT <= max(nProcSpace)]
    for nT in nProcTime
}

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
p.runtime.timestepping_method = 'SDC-FP(i=lg,e=ADDT(lc,n))'
p.runtime.paramsSDC = getSDCSetup(
    nNodes=4,
    nIter=3,
    nodeType='RADAU-RIGHT', 
    qDeltaImplicit='BEPAR', 
    qDeltaExplicit='PIC', 
    qDeltaInitial='BEPAR',
    preSweep = "QDELTA",
    postSweep = "LASTNODE"
)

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
p.parallelization.withNestedOpenMPNumThreads = True


# Main loop
for nT, listNProcSpace in spaceTimePar.items():
    for nS in listNProcSpace:
        
        # TIME parallelization
        ptime = JobParallelizationDimOptions('time')
        ptime.num_cores_per_rank = nT
        ptime.num_threads_per_rank = nT
        ptime.num_ranks = 1
        ptime.threading = nT > 1
        ptime.proc_bind = 'close'

        # SPACE parallelization
        pspace = JobParallelizationDimOptions('space')
        pspace.num_cores_per_rank = nS
        pspace.num_threads_per_rank = nS
        pspace.num_ranks = 1
        pspace.threading = nS > 1
        pspace.proc_bind = 'spread'

        # Temporary solution
        p.runtime.sh_setup_num_threads = nS
        p.runtime.sdcParallel = 1 if nT > 1 else None

        # Setup parallelization
        p.setup_parallelization([ptime, pspace])

        if verbose:
            pspace.print()
            p.parallelization.print()

        p.parallelization.max_wallclock_seconds = 60*60*2

        p.parallelization.init_phase = True
        p.parallelization.pType = 'Space Parallel' if nT < 2 else 'Space-Time Parallel'
        p.parallelization.nProc = nS*nT
        p.parallelization.init_phase = False
        

        p.gen_jobscript_directory()

p.write_compilecommands()
