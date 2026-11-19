#! /bin/bash

#
# Required for Travis CI
#

source ./lib_install_helpers.sh ""

PKG_NAME="make"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/bin/make"
PKG_URL_SRC="make-4.2.1.tar.bz2"

if [ "`uname -s`" != "Linux" ] && [ "`uname -s`" != "Darwin" ]; then
	echo "This script only supports make on Linux systems"
	exit 1
fi

config_setup

config_package $@

config_configure

config_exec ./build.sh || echo_error_exit "Failed build"

config_exec ./make install || echo_error_exit "Failed to .make install"

config_success
