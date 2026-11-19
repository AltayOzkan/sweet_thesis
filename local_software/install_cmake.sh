#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="cmake"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/bin/cmake"
PKG_URL_SRC="cmake-3.31.3.tar.gz"
PKG_SRC_MD5SUM="7e70631e38a615be8f988663e8a07fb8"

config_setup

config_package $@

config_configure_make_default_install

config_make_default_install

config_success
