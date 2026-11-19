#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="MUST"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/bin/must"
PKG_URL_SRC="MUST-v1.10.0.tar.gz"
PKG_SRC_MD5SUM="5b85a0a9c6fdf3866cde9224cd759f81"
PKG_SRC_SHA512SUM="476ef5f809bf118de37324def414f50eeba9d83f3f493a49f863c53be008e3a1d8d86d5b3c3d8c7564d7b9622687a2f620956682ee3138c7d518c7efb6c16f0c"

config_setup

config_package $@

# Compile
mkdir -p build
cd build

config_exec cmake \
	-DCMAKE_BUILD_TYPE=Release \
	-G "Unix Makefiles" \
	-DCMAKE_INSTALL_PREFIX:PATH=$MULE_LOCAL_SOFTWARE_ENV_DIR \
	-DENABLE_TESTS=ON \
	../

config_make_default

config_exec make install

config_success
