#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="NetCDF-C"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libnetcdf.so"
PKG_URL_SRC="netcdf-c-4.9.2.tar.gz"
PKG_SRC_MD5SUM="f48ee01534365006934f0c63d4055ea0"

export CXX=$MULE_MPICXX
export CC=$MULE_MPICC
export FC=$MULE_MPIFC
export F90=$MULE_MPIFC

if [[ "$MULE_CC_COMPILER" = "nvidia" ]]; then
	# Compile for generic architectures
	export CFLAGS="-tp px $CFLAGS"
	export FCFLAGS="-tp px $FCFLAGS"
	echo "New CFLAGS: $CFLAGS"
	echo "New CFLAGS: $FCFLAGS"
fi

config_setup

config_package $@

# Compile
mkdir -p build
cd build || exit 1

config_exec cmake \
	-DCMAKE_BUILD_TYPE=Release \
	-DENABLE_NETCDF_4=ON \
	-DENABLE_NETCDF4=ON \
	-DENABLE_HDF5=ON \
	-DBUILD_SHARED_LIBS=ON \
	-G "Unix Makefiles" \
	"-DCMAKE_INSTALL_PREFIX:PATH=$MULE_LOCAL_SOFTWARE_ENV_DIR" \
	../

config_make_default
config_exec make install

config_success
