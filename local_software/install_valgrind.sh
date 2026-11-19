#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="valgrind"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/bin/valgrind"
PKG_URL_SRC="valgrind-3.21.0.tar.bz2"

config_setup

config_package $@

config_configure_make_default_install

config_success

