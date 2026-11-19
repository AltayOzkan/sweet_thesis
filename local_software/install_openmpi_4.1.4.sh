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
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libompitrace.so"
PKG_URL_SRC="openmpi-4.1.4.tar.bz2"
PKG_SRC_SHA512SUM=c70a92c9b16b8c76a871183f9b180d60861186e64140da897d206d53bc06213f31ea93b31734645f580f4bf28dda5605d85dbce2417e4596955384d961bed653

config_setup

config_package $@

export CFLAGS="-O2"

if [[ "$MULE_CC_COMPILER" = "nvidia" ]]; then
	# Required compile flags
	export CFLAGS="-mno-hle -fPIC $CFLAGS"
	export FCFLAGS="-mno-hle -fPIC $FCFLAGS"
	# Compile for generic architectures
	export CFLAGS="-tp px $CFLAGS"
	export FCFLAGS="-tp px $FCFLAGS"
	echo "New CFLAGS: $CFLAGS"
	echo "New CFLAGS: $FCFLAGS"
fi

config_configure --enable-mpi-fortran

if [[ "$MULE_CC_COMPILER" = "llvm" ]]; then
	#sed -i "s/--whole-archive//" libtool || exit 1
	#sed -i "s/--no-whole-archive//" libtool || exit 1
	sed -i "s/.\$wl-soname .\$wl.\$soname//" libtool || exit 1
fi

config_make_default_install

config_success
