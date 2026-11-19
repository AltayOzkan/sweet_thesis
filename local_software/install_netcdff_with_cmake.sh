#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="NetCDF-Fortran"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libnetcdff.so"
PKG_URL_SRC="netcdf-fortran-4.6.1.tar.gz"
PKG_SRC_MD5SUM="a34fa637abc362776b5165c6e5da324d"


export CXX=$MULE_MPICXX
export CC=$MULE_MPICC
export FC=$MULE_MPIFC
export F90=$MULE_MPIFC

config_setup

config_package $@

# Compile
mkdir -p build
cd build || exit 1

if [[ "$MULE_CC_COMPILER" = "nvidia" ]]; then
	export CFLAGS="-fPIC $CFLAGS"
	export FCFLAGS="-fPIC $FCFLAGS"

	# Compile for generic architectures
	export CFLAGS="-tp px $CFLAGS"
	export FCFLAGS="-tp px $FCFLAGS"
	echo "New CFLAGS: $CFLAGS"
	echo "New CFLAGS: $FCFLAGS"
fi

config_exec cmake \
	-DCMAKE_INSTALL_PREFIX:PATH="${MULE_LOCAL_SOFTWARE_ENV_DIR}" \
        -DCMAKE_BUILD_TYPE="Release" \
        -DnetCDF_LIBRARIES="${MULE_LOCAL_SOFTWARE_ENV_DIR}/lib/libnetcdf.so" \
        -DnetCDF_INCLUDE_DIR="${MULE_LOCAL_SOFTWARE_ENV_DIR}/include" \
        -DBUILD_SHARED_LIBS=ON \
	-G "Unix Makefiles" \
	../

config_make_default
config_exec make install

config_success

