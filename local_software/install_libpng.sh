#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="libpng"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libpng.so"
PKG_URL_SRC="libpng-1.6.29.tar.gz"

config_setup

config_package $@

config_configure_make_default_install

config_success
