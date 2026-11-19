#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="LibXML2"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libxml2.so"
PKG_URL_SRC="libxml2-2.9.14.tar.xz"
PKG_SRC_MD5SUM="b7b3029ac6beb32a7925225515f83ca3"

config_setup

config_package $@

# Compile
mkdir -p build
cd build

config_exec cmake \
	-DCMAKE_BUILD_TYPE=Release \
	-G "Unix Makefiles" \
	-DCMAKE_INSTALL_PREFIX:PATH=$MULE_LOCAL_SOFTWARE_ENV_DIR \
	../

config_make_default

config_exec make install

config_success
