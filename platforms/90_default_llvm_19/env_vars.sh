
#
# Automatically detect the most recent clang++ version
#
# Start at version 30 and search downwards
#

test -z "$CC" && export CC=clang-19
test -z "$CXX" && export CXX=clang++-19
#test -z "$FC" && export FC=flang-new-19
test -z "$FC" && export FC=gfortran

# Use standard LD
test -z "$LD" && export LD=ld


# Setup further MULE variables
#test -z "$MULE_LINK" && export MULE_LINK=$CXX
test -z "$MULE_LINK" && export MULE_LINK=$FC

test -z "$MULE_MPICC" && export MULE_MPICC=mpicc
test -z "$MULE_MPICXX" && export MULE_MPICXX=mpic++
test -z "$MULE_MPIFC" && export MULE_MPIFC=mpif90

# Link with c++ version of MPI since this includes all required clang libs as well
test -z "$MULE_MPILINK" && export MULE_MPILINK=mpic++
test -z "$LINKFLAGS" && export LINKFLAGS="-lgfortran"
#test -z "$MULE_MPILINK" && export MULE_MPILINK=mpif90
#test -z "$LINKFLAGS" && export LINKFLAGS="-lstdc++"


test -z "$MULE_CC_COMPILER" && export MULE_CC_COMPILER="llvm"
test -z "$MULE_CXX_COMPILER" && export MULE_CXX_COMPILER="llvm"
#test -z "$MULE_FC_COMPILER" && export MULE_FC_COMPILER="llvm"
test -z "$MULE_FC_COMPILER" && export MULE_FC_COMPILER="gcc"

