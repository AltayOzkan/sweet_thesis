# First string scaling test with space-time parallelization

## Description

_First strong scaling tests of Parallel SDC implementation_

- fixed time step, fixed space mesh resolution ($1024 \times 1024$ grid)
- measurements :
    1. space parallelization only, increase number of OMP threads $[1,2,4,8,16, ..., N_{max}]$ where $ N_{max}$ is the maximum number of CPU on the system, given by the python function `multiprocessing.cpu_count()`.
    2. time-parallelization with 4 nodes, increase space OMP threads from 1 to $N_{max}/2$.

## Running benchmark

After activating `default_llvm` environment in sweet root :

```bash
$ source activate default_llvm
```

Benchmark steps by step :

```bash
$ ./0_clean.sh      # clean slate
$ ./1_setup.py      # setup compilation and jobs
$ ./2_compile.sh    # compile associated sweet program
$ ./3_run.sh        # run all simulations
$ ./4_process.py    # post process, generate figures, etc ...
```

## OMP settings

When using Intel OneAPI compiler

For one-level parallelism (space only, or time only):

```bash
export OMP_PROC_BIND=close
export OMP_PLACES=cores
export OMP_NUM_THREADS={nThreads}
```

For space-time parallelism (nested):

```bash
export KMP_HOT_TEAMS_MAX_LEVEL=2
export OMP_MAX_ACTIVE_LEVELS=2
export OMP_PLACES=cores
export OMP_PROC_BIND="spread,close"
export OMP_NUM_THREADS={nThreadsTime},{nThreadsSpace}
```

> note : this distribute space threads in the same nodes, and time threads accross nodes. To do the other way around (bet between Martin and Daniel), then just use this

```bash
export OMP_PROC_BIND="close,spread"
```

## Slurm script

For `jusuf`, this one is used :

```bash
#!/bin/bash -x
#SBATCH --account=slmet

#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1

#SBATCH --time=01:00:00
#SBATCH --exclusive
#SBATCH --partition=batch
#SBATCH --disable-turbomode

# Activate SWEET environment
cd ~/sweet
source activate.sh

# Go to simulation directory
cd benchmarks_sphere/parallel_sdc/performance/01_sweetForDaniel

# Get list of nodes
srun hostname > hostfile_${SLURM_JOBID}.out

# Tentative for first touch
export MEMBLOCKALLOC="firsttouch=1,verbose=9"

# Checks
cat proc/meminfo
numactl -H

prefix=""

# Run commands
./0_clean.sh
./1_setup.py
# ./2_compile.sh
./3_run.sh
./4_process.py
```