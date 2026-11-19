#! /bin/bash

source ./lib_install_helpers.sh ""

if [[ "$MULE_CC_COMPILER" = "amd" ]]; then
	# Use cmake installer for 'amd' llvm compiler
	./install_netcdff_with_cmake.sh || exit 1
	exit 0
fi

export CXX=$MULE_MPICXX
export CC=$MULE_MPICC
export FC=$MULE_MPIFC
export F90=$MULE_MPIFC

PKG_NAME="NetCDF-Fortran"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libnetcdff.so"
PKG_URL_SRC="netcdf-fortran-4.6.1.tar.gz"
PKG_SRC_MD5SUM="a34fa637abc362776b5165c6e5da324d"

config_setup

config_package $@

export CXX=$MULE_MPICXX
export CC=$MULE_MPICC
export FC=$MULE_MPIFC 

if [[ "$MULE_CC_COMPILER" = "nvidia" ]]; then
	export CFLAGS="-fPIC $CFLAGS"
	export FCFLAGS="-fPIC $FCFLAGS"

	# Compile for generic architectures
	export CFLAGS="-tp px $CFLAGS"
	export FCFLAGS="-tp px $FCFLAGS"
	echo "New CFLAGS: $CFLAGS"
	echo "New CFLAGS: $FCFLAGS"
fi

#if [[ "$MULE_CC_COMPILER" = "amd" ]]; then
#	# Use C compiler as linker
#	export CFLAGS="-fPIC $CFLAGS"
#	export FCFLAGS="-fPIC $FCFLAGS"
#fi

config_configure	\
               --enable-parallel-tests \
               --enable-shared \
               --disable-fortran-type-check

if [[ "$MULE_CC_COMPILER" = "nvidia" ]]; then
	sed -i "s/wl=\"-Wl,\"/wl=\"-Xlinker \"/" libtool
fi


config_make_default_install

config_success

