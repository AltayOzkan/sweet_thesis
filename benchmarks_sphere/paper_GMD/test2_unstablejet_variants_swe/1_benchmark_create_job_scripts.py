#! /usr/bin/env python3

import sys
import copy
from mule.parHelper import *

from mule.JobMule import *
jg = JobGeneration()

from mule.rexi.REXICoefficients import *
from mule.rexi.trexi.TREXI import *
from mule.rexi.cirexi.CIREXI import *
from mule.rexi.brexi.BREXI import *



#
# Run simulation on cart2d or sphere2d
#
jg.compile.program = 'programs/PDE_SWESphere2D'

jg.unique_id_filter = ['runtime.simparams', 'parallelization', 'runtime.benchmark']


# Verbosity mode
jg.runtime.verbosity = 2

#
# Mode and Grid resolution
#
jg.runtime.space_res_spectral = 512
jg.runtime.space_res_grid = None

#jg.runtime.benchmark_name = "gaussian_bumps_pvd"
jg.runtime.benchmark_name = "galewsky"

#
# Compute error
#
jg.runtime.compute_errors = 0

#
# Preallocate the REXI matrices
#
jg.runtime.rexi_sphere2d_preallocation = 1

#
# Threading across all REXI terms
#
jg.compile.rexi_thread_parallel_sum = "enable"



jg.runtime.f_sphere2d = 0

jg.runtime.viscosity = 0.0


ref_ts_size = 2
ref_ts_order = 4
o=f"order={ref_ts_order}"
ref_ts_method = f"ERK(ln,{o})"
#ref_ts_method = "ln_erk"

ts_order = 2
o=f"order={ts_order}"
ts_methods = [
                f"ETDRK(EXP(lg),ADDT(lc,n),order=2)",
                f"ETDRK(EXP(lg),ADDT(lc,na),order=2)",
                f"SS(ETDRK(EXP(lg),ADDT(lc,n),order=2),IRK(visc(order=2,visc=1e-6),order=2),order=1)",
                f"SS(ETDRK(EXP(lg),ADDT(lc,n),order=2),IRK(visc(order=6,visc=1e-26),order=2),order=1)",
             ]

timestep_size_min = 60
timestep_sizes = [timestep_size_min*(2.0**i) for i in range(0, 5)]

jg.runtime.max_simulation_time = 60 * 60 * 24 * 6.;

#####################################################
#####################################################
#####################################################

jg.runtime.output_timestep_size = 60 * 60 * 24;

#
# Create job scripts
#

jg.runtime.timestepping_order = ts_order
jg.runtime.timestepping_order2 = ts_order


jg_base = copy.deepcopy(jg)


#
# Reference solution
#
jgref = copy.deepcopy(jg_base)
jgref.runtime.rexi_method = None
jgref.runtime.timestepping_method = ref_ts_method
jgref.runtime.timestepping_order = ref_ts_order
jgref.runtime.timestepping_order2 = ref_ts_order
jgref.runtime.timestep_size = 2
jgref.runtime.space_res_spectral = 512

params_pspace_num_cores_per_rank = [jgref.platform_resources.num_cores_per_socket]
#params_pspace_num_threads_per_rank = [i for i in range(1, jg.platform_resources.num_cores_per_socket+1)]
params_pspace_num_threads_per_rank = [jgref.platform_resources.num_cores_per_socket]
params_ptime_num_cores_per_rank = [1]

# Update TIME parallelization
ptime = JobParallelizationDimOptions('time')
ptime.num_cores_per_rank = 2
ptime.num_threads_per_rank = 1 #pspace.num_cores_per_rank
ptime.num_ranks = 1

pspace = JobParallelizationDimOptions('space')
pspace.num_cores_per_rank = 16
###pspace.num_threads_per_rank = params_pspace_num_cores_per_rank[-1]
pspace.num_threads_per_rank = 16
pspace.num_ranks = 1

# Setup parallelization (uncomment if simulation in parallel)
##jgref.setup_parallelization([pspace, ptime])


jgref.reference_job = True
jgref.gen_jobscript_directory()
jgref.reference_job = False
 

for tsm in ts_methods:
    for timestep_size in timestep_sizes:

        N = int(timestep_sizes[0] / timestep_size * 512)

        # Create new job description
        jg = copy.deepcopy(jg_base)

        jg.reference_job_unique_id = jgref.job_unique_id

        jg.runtime.space_res_spectral = N
        jg.runtime.timestepping_method = tsm
        jg.runtime.timestep_size = timestep_size

        if jg.runtime.max_simulation_time % jg.runtime.timestep_size != 0:
            print("simtime: "+str(jg.runtime.max_simulation_time))
            print("timestep_size: "+str(jg.runtime.timestep_size))
            raise Exception("Invalid time step size (not remainder-less dividable)")

        params_pspace_num_cores_per_rank = [jg.platform_resources.num_cores_per_socket]
        #params_pspace_num_threads_per_rank = [i for i in range(1, jg.platform_resources.num_cores_per_socket+1)]
        params_pspace_num_threads_per_rank = [jg.platform_resources.num_cores_per_socket]
        params_ptime_num_cores_per_rank = [1]

        # Update TIME parallelization
        ptime = JobParallelizationDimOptions('time')
        ptime.num_cores_per_rank = 2
        ptime.num_threads_per_rank = 1 #pspace.num_cores_per_rank
        ptime.num_ranks = 1

        pspace = JobParallelizationDimOptions('space')
        pspace.num_cores_per_rank = 16
        ###pspace.num_threads_per_rank = params_pspace_num_cores_per_rank[-1]
        pspace.num_threads_per_rank = 16
        pspace.num_ranks = 1

        # Setup parallelization (uncomment if simulation in parallel)
        ##jg.setup_parallelization([pspace, ptime])

        jg.gen_jobscript_directory()
