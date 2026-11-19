#! /usr/bin/env python3
#
#  Create series of job to be run with sweet
#
#  Pedro Peixoto <pedrosp@ime.usp.br>
#  modified from Martin Schreiber initial job_create
#
#-------------------------------------------------------

import os
import sys
import stat
import math
import copy
from glob import glob
from itertools import product

#Classes containing sweet compile/run basic option
from mule.JobGeneration import *
from mule.SWEETRuntimeParametersScenarios import *
from mule.JobParallelization import *
from mule.JobParallelizationDimOptions import *

def create_tsm(method, adv_type, order, visc_order, visc_coeff):

    if visc_order > 0:
        if method == "IMEX1":
            return "SS(SS(IRK(l,order={0}),ERK(ADDT(na_{1},nr_{2}),order={3}),order={4}),IRK(visc(order={5},visc={6}),order=1),order=1)".format(order, adv_type, adv_type, order, order, visc_order, visc_coeff)
        elif method == "IMEX2":
            return "SS(SS(ERK(ADDT(na_{1},nr_{2}),IRK(l,order={0}),order={3}),order={4}),IRK(visc(order={5},visc={6}),order=1),order=1)".format(adv_type, adv_type, order, order, order, visc_order, visc_coeff)
        elif method == "SETTLS":
            return "SS(SETTLS(lg,na_{0}(sl_order=2),ADDT(lc,nr_{1}),order={2}),IRK(visc(order={3},visc={4}),order=1),order=1)".format(adv_type, adv_type, order, visc_order, visc_coeff)
        elif method == "ETDRK":
            return "SS(ETDRK(EXP(lg),ADDT(lc,na_{0},nr_{1}),order={2}),IRK(visc(order={3},visc={4}),order=1),order=1)".format(adv_type, adv_type, order, visc_order, visc_coeff)
        elif method == "SLETDRK":
            return "SS(SLETDRK(EXP(lg),na_{0}(sl_order=2),ADDT(lc,nr_{1}),order={2},version=default),IRK(visc(order={3},visc={4}),order=1),order=1)".format(adv_type, adv_type, order, visc_order, visc_coeff)
        elif method == "SLETDRK-old":
            return "SS(SLETDRK(EXP(lg),na_{0}(sl_order=2),ADDT(lc,nr_{1}),order={2},version=deprecated),IRK(visc(order={3},visc={4}),order=1),order=1)".format(adv_type, adv_type, order, visc_order, visc_coeff)
    else:
        if method == "IMEX1":
            return "SS(IRK(l,order={0}),ERK(ADDT(na_{1},nr_{2}),order={3}),order={4})".format(order, adv_type, adv_type, order, order)
        elif method == "SETTLS":
            return "SETTLS(lg,na_{0}(sl_order=2),ADDT(lc,nr_{1}),order={2})".format(adv_type, adv_type, order, visc_order, visc_coeff)
        elif method == "ETDRK":
            return "ETDRK(EXP(lg),ADDT(lc,na_{0},nr_{1}),order={2})".format(adv_type, adv_type, order, visc_order, visc_coeff)
        elif method == "SLETDRK":
            return "SLETDRK(EXP(lg),na_{0}(sl_order=2),ADDT(lc,nr_{1}),order={2},version=default)".format(adv_type, adv_type, order, visc_order, visc_coeff)
        elif method == "SLETDRK-old":
            return "SLETDRK(EXP(lg),na_{0}(sl_order=2),ADDT(lc,nr_{1}),order={2},version=deprecated)".format(adv_type, adv_type, order, visc_order, visc_coeff)


#Create main compile/run options
jg = JobGeneration()

#Get Earth parameters (if necessary)
earth = EarthMKSDimensions()

#
# Run simulation on plane or sphere
#
#Basic plane options
jg.compile.mode = "debug"
jg.compile.sweet_mpi = "enable"


jg.compile.sphere2d_spectral_space = 'enable';
jg.compile.sphere2d_spectral_dealiasing = 'enable';

# Verbosity mode
jg.runtime.verbosity = 2

jg.runtime.output_file_mode = 'bin';

#
# Benchmark ID
# 14: Steady diagonal benchmark
#
#jg.runtime.bench_id = 1
jg.runtime.benchmark_name = "galewsky"

#
# Compute error or difference to initial data
#
####jg.runtime.compute_error = 0

# Enable/Disbale GUI
jg = DisableGUI(jg)

#
# REXI method
jg.runtime.rexi_method = 'direct'
#jg.runtime.rexi_use_direct_solution = 1


max_simulation_time = 60 * 60 * 24. * 5.;

#
# Time, Mode and Physical resolution
#
timestep_size_reference = 60.;
timestep_size_fine = 60.; #3600 #1 hour  #864000/10 #1 day

jg.runtime.max_simulation_time = max_simulation_time; #1 day #timestep_size_reference #864000 #10 days
jg.runtime.output_timestep_size = max_simulation_time;
datastorage = jg.runtime.max_simulation_time / jg.runtime.output_timestep_size
if datastorage > 200:
	print("Warning::Too much data will be stored, are you sure you wish to run this?")

jg.runtime.exp_direct_precompute_phin = 1;

ref_ts_method = create_tsm(method = "IMEX1", adv_type = "uv", order = 2, visc_order = 0, visc_coeff = 0)
ref_ts_order = 2
ref_timestep_size = timestep_size_reference
ref_res_spectral = 256

jg.runtime.timestep_size = ref_timestep_size
jg.runtime.space_res_spectral = ref_res_spectral
jg.runtime.rexi_method = None
jg.runtime.timestepping_method = ref_ts_method
jg.runtime.timestepping_order = ref_ts_order
jg.runtime.timestepping_order2 = ref_ts_order

jg_base = copy.deepcopy(jg)


#
# Reference solution
#
jgref = copy.deepcopy(jg_base)

jgref.compile.program = "programs/PDE_SWESphere2D"

jgref.compile.parareal = "none";
jgref.compile.xbraid = "none";
jgref.runtime.parareal_enabled = 0;
jgref.runtime.xbraid_enabled = 0;

jgref.runtime.timestep_size = 2
jgref.runtime.space_res_spectral = 512
jgref.runtime.rexi_method = None
jgref.runtime.timestepping_method =  "ERK(ln,order=4)"
jgref.runtime.timestepping_order = 4
jgref.runtime.timestepping_order2 = 4


params_pspace_num_cores_per_rank = [jgref.platform_resources.num_cores_per_socket]
#params_pspace_num_threads_per_rank = [i for i in range(1, jg.platform_resources.num_cores_per_socket+1)]
params_pspace_num_threads_per_rank = [jgref.platform_resources.num_cores_per_socket]
params_ptime_num_cores_per_rank = [1]

# Update TIME parallelization
ptime = JobParallelizationDimOptions('time')
ptime.num_cores_per_rank = 1
ptime.num_threads_per_rank = 1 #pspace.num_cores_per_rank
ptime.num_ranks = 1

pspace = JobParallelizationDimOptions('space')
pspace.num_cores_per_rank = 32
###pspace.num_threads_per_rank = params_pspace_num_cores_per_rank[-1]
pspace.num_threads_per_rank = 16
pspace.num_ranks = 1

# Setup parallelization
jgref.setup_parallelization([pspace, ptime])

jgref.reference_job = True
jgref.gen_jobscript_directory()
jgref.reference_job = False

ref_job = jgref.p_job_dirpath



#
# Reference solution (fine)
#
jgfine = copy.deepcopy(jg_base)

jgfine.compile.program = "programs/PDE_SWESphere2D"

jgfine.compile.parareal = "none";
jgfine.compile.xbraid = "none";
jgfine.runtime.parareal_enabled = 0;
jgfine.runtime.xbraid_enabled = 0;

params_pspace_num_cores_per_rank = [jgfine.platform_resources.num_cores_per_socket]
#params_pspace_num_threads_per_rank = [i for i in range(1, jg.platform_resources.num_cores_per_socket+1)]
params_pspace_num_threads_per_rank = [jgfine.platform_resources.num_cores_per_socket]
params_ptime_num_cores_per_rank = [1]

# Update TIME parallelization
ptime = JobParallelizationDimOptions('time')
ptime.num_cores_per_rank = 1
ptime.num_threads_per_rank = 1 #pspace.num_cores_per_rank
ptime.num_ranks = 1

pspace = JobParallelizationDimOptions('space')
pspace.num_cores_per_rank = 32
###pspace.num_threads_per_rank = params_pspace_num_cores_per_rank[-1]
pspace.num_threads_per_rank = 16
pspace.num_ranks = 1

# Setup parallelization
jgfine.setup_parallelization([pspace, ptime])

jgfine.reference_job = True
jgfine.gen_jobscript_directory()
jgfine.reference_job = False

fine_job = jgfine.p_job_dirpath



# Create new job description
jg = copy.deepcopy(jg_base)


jg.compile.program = "programs/xbraid_PDE_SWESphere2D"
jg.compile.xbraid_sphere2d = "enable"

jg.compile.xbraid = "mpi";
jg.runtime.xbraid_enabled = 1;
jg.runtime.xbraid_max_levels = 3
jg.runtime.xbraid_skip = 1
jg.runtime.xbraid_min_coarse = 2
jg.runtime.xbraid_nrelax = 1
jg.runtime.xbraid_nrelax0 = -1
jg.runtime.xbraid_tol = 0.
jg.runtime.xbraid_tnorm = 2
jg.runtime.xbraid_cfactor = 2
jg.runtime.xbraid_cfactor0 = -1
jg.runtime.xbraid_max_iter = 26
jg.runtime.xbraid_fmg = 0
jg.runtime.xbraid_res = 0
jg.runtime.xbraid_storage = 0
jg.runtime.xbraid_print_level = 2
jg.runtime.xbraid_access_level = 2
jg.runtime.xbraid_run_wrapper_tests = 0
jg.runtime.xbraid_fullrnorm = 2
jg.runtime.xbraid_use_seq_soln = 0
jg.runtime.xbraid_use_rand = 1
jg.runtime.xbraid_pt = 1
jg.runtime.xbraid_timestepping_method = "l_irk_n_erk,lg_exp_na_sl_lc_nr_etdrk_uv"
jg.runtime.xbraid_timestepping_order = 2
jg.runtime.xbraid_timestepping_order2 = 2
jg.runtime.xbraid_verbosity = 0;
jg.runtime.xbraid_viscosity_order = 2;
jg.runtime.xbraid_viscosity_coefficient = str(jg.runtime.viscosity) + ",1e6";




cfactors = [4]; ## coarsening factor between levels
nbs_levels = [2] ## number of levels
nb_pts = [1]; ## number of parallel processors in time
nrelaxs = [0];
spatial_coarsening = [64];
visc_coefs = [1e15,1e16,1e17] 
tsms = [
           "ETDRK",
       ]


jg.runtime.xbraid_load_ref_csv_files = 1;
jg.runtime.xbraid_path_ref_csv_files = fine_job;
jg.runtime.xbraid_load_fine_csv_files = 1;
jg.runtime.xbraid_path_fine_csv_files = fine_job;
jg.runtime.xbraid_store_iterations = 0;


jg.runtime.timestep_size = timestep_size_reference;
jg.runtime.xbraid_skip = 1;
jg.runtime.xbraid_fmg = 1;
jg.runtime.xbraid_fmg_vcyc = 1;



for (tsm,nb_levels,cfactor,nrelax,coarsening,nb_pt,visc_coef) in product(tsms,nbs_levels,cfactors,nrelaxs,spatial_coarsening,nb_pts,visc_coefs):

    jg.reference_job_unique_id = jgfine.job_unique_id

    if visc_coef == 0:
        visc_order = 0
    elif visc_coef < 1e10:
        visc_order = 2
    elif visc_coef < 1e20:
        visc_order = 4
    else:
        visc_order = 6

    jg.runtime.xbraid_timestepping_method = ref_ts_method + ";" + create_tsm(method = tsm, adv_type = "uv", order = 2, visc_order = visc_order, visc_coeff = visc_coef)

    jg.runtime.xbraid_cfactor = cfactor;
    jg.runtime.xbraid_max_levels = nb_levels;
    jg.runtime.xbraid_pt = nb_pt;
    jg.runtime.xbraid_spatial_coarsening = coarsening;
    jg.runtime.xbraid_nrelax = nrelax;

    params_pspace_num_cores_per_rank = [jg.platform_resources.num_cores_per_socket]
    #params_pspace_num_threads_per_rank = [i for i in range(1, jg.platform_resources.num_cores_per_socket+1)]
    params_pspace_num_threads_per_rank = [jg.platform_resources.num_cores_per_socket]
    params_ptime_num_cores_per_rank = [1]

    # Update TIME parallelization
    ptime = JobParallelizationDimOptions('time')
    ptime.num_cores_per_rank = 1
    ptime.num_threads_per_rank = 1 #pspace.num_cores_per_rank
    ptime.num_ranks = nb_pt

    pspace = JobParallelizationDimOptions('space')
    pspace.num_cores_per_rank = 32
    ###pspace.num_threads_per_rank = params_pspace_num_cores_per_rank[-1]
    pspace.num_threads_per_rank = 16
    pspace.num_ranks = 1

    # Setup parallelization (uncomment if simulation in parallel)
    ##jg.setup_parallelization([pspace, ptime])


    jg.gen_jobscript_directory()
