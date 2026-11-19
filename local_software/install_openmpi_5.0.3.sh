#! /bin/bash

#
# OpenMPI is deprecated since this is troublesome with valgrind
#

source ./lib_install_helpers.sh ""

export F90="$FC"

echo ""
echo "WARNING: With an llvm-based compiler, the most recent version of"
echo "	libstdc++-XX-dev"
echo "is required where 'XX' represents the gcc version"
echo ""

PKG_NAME="OpenMPI"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libmpi.so"
PKG_URL_SRC="openmpi-5.0.3.tar.bz2"
PKG_SRC_MD5SUM="af6896a78969b258da908d424c1c34ca"

config_setup

config_package $@

# Disable GPUs
CONF_OPTS=""
CONF_OPTS+=" --without-cuda"
CONF_OPTS+=" --without-hip"

# Disable ROMIO (causes trouble with intel compiler)
CONF_OPTS+=" --disable-io-romio"

#export CFLAGS="-O2 $CFLAGS"

if [[ "$MULE_CC_COMPILER" = "nvidia" ]]; then
	# nvfortran would complain about missing -FPIC
	export CFLAGS="${CFLAGS} -fPIC"
	export FCFLAGS="${FCFLAGS} -fPIC"

	# Flag required for OpenMPI: https://forums.developer.nvidia.com/t/atomic-hle-release-undefined-fail-to-build-openmpi-with-nvhpc-23-11-and-24-1-success-with-23-7/282000/2
	export CFLAGS="${CFLAGS} -mno-hle"

	# Compile for generic architectures
	export CFLAGS="-tp px $CFLAGS"
	export FCFLAGS="-tp px $FCFLAGS"

	# Remove all lines with this option
	sed -i "s/.*--enable-new-dtags.*//" configure || exit 1
fi

echo_info "CFLAGS: ${CFLAGS}"
echo_info "CXXFLAGS: ${CXXFLAGS}"
echo_info "FCFLAGS: ${FCFLAGS}"

config_configure $CONF_OPTS --enable-mpi-fortran --disable-wrapper-rpath --disable-wrapper-runpath --with-threads=pthreads


if [[ "$MULE_CC_COMPILER" = "llvm" ]]; then
	#sed -i "s/--whole-archive//" libtool || exit 1
	#sed -i "s/--no-whole-archive//" libtool || exit 1
	sed -i "s/.\$wl-soname .\$wl.\$soname//" libtool || exit 1
elif [[ "$MULE_CC_COMPILER" = "nvidia" ]]; then
	#sed -i "s/--enable-new-dtags//" libtool || exit 1
	# Remore this problematic option for nvidia compiler/linker
	sed -i "s/-Wl,--enable-new-dtags//" $(find -name Makefile) || exit 1
fi

config_make_default_install V=1

config_success
