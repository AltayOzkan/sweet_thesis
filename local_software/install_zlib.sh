#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="zlib"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libz.a"
PKG_URL_SRC="zlib-1.3.1.tar.gz"
PKG_SRC_SUBDIR="zlib-1.3.1"
PKG_SRC_SHA512SUM="580677aad97093829090d4b605ac81c50327e74a6c2de0b85dd2e8525553f3ddde17556ea46f8f007f89e435493c9a20bc997d1ef1c1c2c23274528e3c46b94f"


if [[ "$MULE_CC_COMPILER" = "nvidia" ]]; then
	export CFLAGS="-fPIC $CFLAGS"
	export FCFLAGS="-fPIC $FCFLAGS"
	# Versioned zlib required. Must be specified manually here for nvc
	export LDFLAGS="-Wl,--version-script,zlib.map $LDFLAGS"

	if [[ ! -z "${GITLAB_CI}" ]]; then
		# Compile for generic architectures
		export CFLAGS="-tp px $CFLAGS"
		export FCFLAGS="-tp px $FCFLAGS"
		echo "New CFLAGS: $CFLAGS"
		echo "New CFLAGS: $FCFLAGS"
	fi
fi

config_setup

config_package $@

config_configure

config_make_default_install V=1

config_success
