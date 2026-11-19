
# Setup Intel compiler variables from default install location


function activate_platform_env()
{
        #
        # This activates the miniconda environment.
        # This can be linked up with
        #       PROMPT_COMMAND='activate_platform_env'
        #

	if command -v ifx &> /dev/null; then
		type ifx
		echo_info "Intel compiler found"
	else
		INTEL_DIR="${MULE_LOCAL_SOFTWARE_DIR}/env_${MULE_PLATFORM_ID}/intel/"

		if [[ ! -e "${INTEL_DIR}" ]]; then
			return 0
		fi

		source "${INTEL_DIR}/2025.0/oneapi-vars.sh" || return 0 2>/dev/null

        	echo_info "Intel OneAPI activated - disabling prompt command"
	fi

        export PROMPT_COMMAND="${PROMPT_COMMAND/activate_platform_env;/}"
        export PROMPT_COMMAND="${PROMPT_COMMAND/activate_platform_env/}"
        return 0
}

export -f activate_platform_env

if [[ -z "${PROMPT_COMMAND+x}" ]]; then
	export PROMPT_COMMAND="activate_platform_env"
else
	export PROMPT_COMMAND="activate_platform_env;${PROMPT_COMMAND}"
fi

activate_platform_env

#
# New intel compilers
#

test -z "$CC" && export CC=icx
test -z "$CXX" && export CXX=icpx

test -z "$FC" && export FC=ifx

# Setup further MULE variables
test -z "$MULE_LINK" && export MULE_LINK=$CXX

# MPI specific parts
#test -z "$MULE_MPICC" && export MULE_MPICC=mpiicx
test -z "$MULE_MPICC" && export MULE_MPICC=mpicc
#test -z "$MULE_MPICXX" && export MULE_MPICXX=mpiicpx
test -z "$MULE_MPICXX" && export MULE_MPICXX=mpic++
#test -z "$MULE_MPIFC" && export MULE_MPIFC=mpiifx
test -z "$MULE_MPIFC" && export MULE_MPIFC=mpif90

# Link with c++ version of MPI since this includes all required clang libs as well
#test -z "$MULE_MPILINK" && export MULE_MPILINK=mpiicpc
#test -z "$MULE_MPILINK" && export MULE_MPILINK=mpic++
#test -z "$LINKFLAGS" && export LINKFLAGS="-lifcore"

test -z "$MULE_MPILINK" && export MULE_MPILINK=mpif90
test -z "$LINKFLAGS" && export LINKFLAGS="-cxxlib -nofor-main"

#test -z "$LINKFLAGS" && export LINKFLAGS="-lgfortran"
#test -z "$MULE_MPILINK" && export MULE_MPILINK=mpif90
#test -z "$LINKFLAGS" && export LINKFLAGS="-lstdc++"



# Use standard LD
test -z "$LD" && export LD=ld

# Setup environment variables to make Intel's MPI use also Intel's compiler
export I_MPI_CC=icx
export I_MPI_CXX=icpx
export I_MPI_F77=ifx
export I_MPI_F90=ifx
#export I_MPI_F77=gfortran
#export I_MPI_F90=gfortran

#test -z "MULE_MPILINKFLAGS" && export MULE_MPILINKFLAGS=-lstdc++


test -z "$MULE_CC_COMPILER" && export MULE_CC_COMPILER="intel"
test -z "$MULE_CXX_COMPILER" && export MULE_CXX_COMPILER="intel"
test -z "$MULE_FC_COMPILER" && export MULE_FC_COMPILER="intel"
#test -z "$MULE_FC_COMPILER" && export MULE_FC_COMPILER="gcc"

