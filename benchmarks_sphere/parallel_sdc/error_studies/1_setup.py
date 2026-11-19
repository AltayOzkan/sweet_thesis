#! /usr/bin/env python
import copy

from mule.JobGeneration import JobGeneration
from mule.JobParallelizationDimOptions import JobParallelizationDimOptions

from mule.JobGeneration import JobGeneration
from mule.JobParallelizationDimOptions import JobParallelizationDimOptions
from mule.sdc import getSDCSetup

jgBase = JobGeneration()
verbose = True

jgBase.unique_id_filter = [
    "compile",
    "runtime.max_simulation_time",
    "runtime.benchmark",
    "parallelization",
]

# Main parameters
nPointsSpace = 512
dt0 = 128/nPointsSpace*60
tEnd = 60*60*24*6

# Compilation settings
jgBase.compile.program = 'programs/PDE_SWESphere2D'
jgBase.compile.mode = 'release'
jgBase.compile.benchmark_timings = "enable"

jgBase.compile.cart2d_spectral_space = "enable"
jgBase.compile.cart2d_spectral_dealiasing = "disable"
jgBase.compile.sphere2d_spectral_space = "enable"
jgBase.compile.sphere2d_spectral_dealiasing = "enable"

jgBase.compile.threading = 'omp'
jgBase.compile.parallel_sdc_par_model = 'omp'

jgBase.compilecommand_in_jobscript = False

# Runtime settings
jgBase.runtime.benchmark_name = "galewsky"
jgBase.runtime.timestepping_method = "ERK(ln,order=4)"
jgBase.runtime.space_res_spectral = nPointsSpace

jgBase.runtime.max_simulation_time = tEnd
jgBase.runtime.output_timestep_size = tEnd
jgBase.runtime.output_file_mode = "bin"

jgBase.runtime.verbosity = 0
jgBase.runtime.instability_checks = 0
jgBase.runtime.viscosity = 0.0

# Parallelization settings
jgBase.parallelization.core_oversubscription = False
jgBase.parallelization.core_affinity = 'compact'
jgBase.parallelization.withNestedOpenMPNumThreads = True

def setupParallelization(jg, spacePar=None, timePar=None):
    parLevels = []

    # TIME parallelization
    if timePar is not None:
        nT, tAffinity = timePar
        pTime = JobParallelizationDimOptions('time')
        pTime.num_cores_per_rank = nT
        pTime.num_threads_per_rank = nT
        pTime.num_ranks = 1
        pTime.threading = nT > 1
        pTime.proc_bind = tAffinity
        parLevels.append(pTime)
    else:
        nT = 1

    # SPACE parallelization
    if spacePar is not None:
        nS, sAffinity = spacePar
        pSpace = JobParallelizationDimOptions('space')
        pSpace.num_cores_per_rank = nS
        pSpace.num_threads_per_rank = nS
        pSpace.num_ranks = 1
        pSpace.threading = nS > 1
        pSpace.proc_bind = sAffinity
        parLevels.append(pSpace)
    else:
        nS = 1

    # Temporary solution
    jg.runtime.sh_setup_num_threads = nS
    jg.runtime.sdcParallel = 1 if nT > 1 else None

    # Setup parallelization
    jg.setup_parallelization(parLevels)
    # print("INFO [Script] Parallelization for reference job")
    # jg.parallelization.print()

jgBase.compilecommand_in_jobscript = False

compile_commands_accum = []
def compileCommandsAccum(jg):
    for i in jg.get_compilecommands_accum():
        if i not in compile_commands_accum:
            compile_commands_accum.append(i)

methods = {
    "IMEX-o2": { # Reference method for comparison
        "ts" : "SS(IRK(lg,order=2),ERK(ADDT(lc,n),order=2),order=2)",
        "spacePar": (64, "close"),
        "timePar": None,
        "dtList": [dt0*k for k in [0.25, 0.5, 1, 2, 3]],
        "paramsSDC": None
    },
    "pSDC-QDeltaInit": {
        "ts": "SDC-FP(i=lg,ADDT(lc,n))",
        "spacePar": (32, "spread"),
        "timePar": (4, "close"),
        # 'timePar': None,
        "dtList": [dt0*k for k in [1, 2, 4, 8, 10, 12, 14, 16, 18, 20]],
        "paramsSDC" : dict(
            nNodes=4,
            nIter=3,
            nodeType='RADAU-RIGHT', 
            qDeltaImplicit=["DNODES-2", "DNODES-3", "DNODES-4"], 
            qDeltaExplicit='PIC', 
            qDeltaInitial='BEPAR',
            preSweep = "QDELTA",
            postSweep = "LASTNODE"
            )
    },
    "pSDC-QDeltaInit2": {
        "ts": "SDC-FP(i=lg,ADDT(lc,n))",
        "spacePar": (32, "spread"),
        "timePar": (4, "close"),
        # 'timePar': None,
        "dtList": [dt0*k for k in [1, 2, 4, 8, 10, 12, 14, 16, 18, 20]],
        "paramsSDC" : dict(
            nNodes=4,
            nIter=4,
            nodeType='RADAU-RIGHT', 
            qDeltaImplicit=["DNODES-2", "DNODES-3", "DNODES-4", "MIN-SR-S"], 
            qDeltaExplicit='PIC', 
            qDeltaInitial='BEPAR',
            preSweep = "QDELTA",
            postSweep = "LASTNODE"
            )
    },
    "pSDC-CopyInit": {
        "ts": "SDC-FP(i=lg,ADDT(lc,n))",
        "spacePar": (32, "spread"),
        "timePar": (4, "close"),
        # 'timePar': None,
        "dtList": [dt0*k for k in [1, 2, 4, 8, 10, 12, 14, 16, 18, 20]],
        "paramsSDC" : dict(
            nNodes=4,
            nIter=4,
            nodeType='RADAU-RIGHT', 
            qDeltaImplicit=["DNODES-1", "DNODES-2", "DNODES-3", "DNODES-4"], 
            qDeltaExplicit='PIC', 
            qDeltaInitial='BEPAR',
            preSweep = "COPY",
            postSweep = "LASTNODE"
            )
    },
}

"""
Reference job
"""
jgBase.reference_job_unique_id = None
if True:
    jgRef = copy.deepcopy(jgBase)

    jgRef.runtime.timestep_size  = dt0/10
    jgRef.runtime.timestepping_method = "ERK(ln,order=4)"

    setupParallelization(jgRef, spacePar=(64, "close"))

    jgRef.reference_job = True
    jgRef.parallelization.max_wallclock_seconds = 4*60*60

    jgRef.gen_jobscript_directory("job_bench_reference_"+jgRef.getUniqueID())
    compileCommandsAccum(jgRef)

    # Set the unique ID in the base job!
    jgBase.reference_job_unique_id = jgRef.job_unique_id


if True:
    """
    Create benchmarks
    """

    for method, params in methods.items():
        
        jg = copy.deepcopy(jgBase)
        jg.runtime.timestepping_method = params["ts"]
        jg.runtime.paramsSDC = getSDCSetup(**params["paramsSDC"])

        for dt in params["dtList"]:
            
            jg.runtime.timestep_size = dt
            setupParallelization(jg, spacePar=params["spacePar"], timePar=params["timePar"])
            jg.gen_jobscript_directory("job_bench_"+jg.getUniqueID())
            compileCommandsAccum(jg)


jgBase.write_compilecommands(content_accum=compile_commands_accum)
