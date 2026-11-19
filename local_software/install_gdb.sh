#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="gdb"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/bin/gdb"
PKG_URL_SRC="gdb-9.1.tar.xz"

config_setup

config_package $@

config_exec mkdir -p build
config_exec cd build
config_exec ../configure --prefix=$MULE_LOCAL_SOFTWARE_ENV_DIR
config_make_default
config_make_install
#config_configure_make_default_install

config_success
