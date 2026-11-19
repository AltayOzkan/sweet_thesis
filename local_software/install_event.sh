#! /bin/bash

source ./lib_install_helpers.sh ""


PKG_NAME="libevent"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libevent.a"
PKG_URL_SRC="libevent-2.1.11-stable.tar.gz"

config_setup

config_package $@

config_configure_make_default_install

config_success


