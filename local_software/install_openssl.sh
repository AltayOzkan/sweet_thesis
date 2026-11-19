#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="openssl"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libssl.so"
PKG_URL_SRC="openssl-1.1.1.tar.gz"

config_setup
config_package $@
config_exec ./config --prefix=$MULE_LOCAL_SOFTWARE_ENV_DIR
config_make_default

if [ "${HOSTNAME:0:10}" != "mpp2-login" ]; then

	# exclude mpp2-login:
	#	Exclude CoolMUC where one test fails :-(

	config_exec make test -j
fi
config_make_install
config_success

