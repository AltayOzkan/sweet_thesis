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

if [[ "$MULE_CC_COMPILER" = "nvidia" ]]; then
	#export CXX=$MULE_MPICXX
	#export CC=$MULE_MPICC
	#export FC=$MULE_MPIFC 

	#export CFLAGS="--compiler-options -fPIC -O0 $CFLAGS"
	config_configure \
		--enable-shared \
		--enable-static \
		--disable-libxml2
else
	export CXX=$MULE_MPICXX
	export CC=$MULE_MPICC
	export FC=$MULE_MPIFC 

	config_configure \
               --enable-parallel \
               --enable-netcdf4 \
               --enable-static=no \
               --enable-parallel-tests \
               --enable-shared \
               --disable-libxml2 \
               --disable-dap \
	       --disable-byterange

fi

if [[ "$MULE_CC_COMPILER" = "nvidia" ]]; then
	sed -i "s/wl=\"-Wl,\"/wl=\"-Xlinker \"/" libtool
fi

config_make_default_install

config_success
