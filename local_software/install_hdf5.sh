#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="HDF5"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libhdf5.so"
PKG_URL_SRC="hdf5-1.14.3.tar.bz2"
PKG_SRC_SUBDIR="hdf5-1.14.3"
PKG_SRC_MD5SUM="90d2568cb0250d70559999da0cbe6cb9"


export CXX=$MULE_MPICXX
export CC=$MULE_MPICC
export FC=$MULE_MPIFC
export LD=$MULE_MPIFC

if [[ "$MULE_CC_COMPILER" = "nvidia" ]]; then
	export CFLAGS="-fPIC $CFLAGS"
	export FCFLAGS="-fPIC $FCFLAGS"

	# Compile for generic architectures
	export CFLAGS="-tp px $CFLAGS"
	export FCFLAGS="-tp px $FCFLAGS"
	echo "New CFLAGS: $CFLAGS"
	echo "New CFLAGS: $FCFLAGS"
fi


config_setup

config_package $@


if [[ "$MULE_CC_COMPILER" = "nvidia" ]]; then
	config_configure --enable-parallel --with-pic --with-zlib
	sed -i "s/wl=\"-Wl,\"/wl=\"-Xlinker \"/" libtool
else
	config_configure --enable-parallel --with-zlib
fi

config_make_default_install V=1

config_success
