
#
# Default GNU configuration file
#

#
# Compiler environment
#

test -z "$FC" && export FC=gfortran-15
test -z "$CC" && export CC=gcc-15
test -z "$CXX" && export CXX=g++-15
test -z "$LD" && export LD=ld


export MULE_LINK=$MULE_CXX

export MULE_MPICC=mpicc
export MULE_MPICXX=mpic++
export MULE_MPIFC=mpif90

if true; then
	# If we link with mpif90, we have to add stdc++ for C++
	export MULE_MPILINK=mpif90
	export MULE_MPILIBS=stdc++
else
	export MULE_MPILINK=mpic++
	export MULE_MPILIBS=
fi


export MULE_CC_COMPILER=gcc
export MULE_CXX_COMPILER=gcc
export MULE_FC_COMPILER=gcc

