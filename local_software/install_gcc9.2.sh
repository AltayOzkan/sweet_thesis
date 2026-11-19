#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="gcc"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/bin/gcc-9.2"
#PKG_URL_SRC="gcc-8.2.0.tar.xz"
PKG_URL_SRC="gcc-9.2.0.tar.xz"

config_setup

config_package $@

echo_info "Downloading additional packages"
./contrib/download_prerequisites || echo_error_exit "Failed to download other required packages"

config_configure --disable-multilib --enable-languages=c++,fortran  --prefix=$MULE_LOCAL_SOFTWARE_ENV_DIR --program-suffix=-9.2

config_make_default_install

for i in g++ gcc gcc-ar gcc-nm gcc-ranlib gfortran gcov gcov-tool gfortran; do
	ln -sf "$MULE_LOCAL_SOFTWARE_ENV_DIR/bin/$i-9.2" "$MULE_LOCAL_SOFTWARE_ENV_DIR/bin/$i" || echo_error_exit "FAILED to create sym links"
done

config_success

