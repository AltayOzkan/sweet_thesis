#! /bin/bash

source ./lib_install_helpers.sh ""

# We need to set this manually since AMD packages also extract files into the main folder
PKG_SRC_SUBDIR="aocc-compiler-5.0.0"

PKG_NAME="AMD_AOCC"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/opt/${PKG_SRC_SUBDIR}/bin/flang"
PKG_URL_SRC="https://download.amd.com/developer/eula/aocc/aocc-5-0/${PKG_SRC_SUBDIR}.tar"
PKG_SRC_MD5SUM="c01ee764a8370a2ed546c1a38e41bb42"

config_setup

config_package $@

config_exec cd ../
config_exec mkdir -p "${MULE_LOCAL_SOFTWARE_ENV_DIR}/opt/"

# Remove an existing installation
if [[ ! -z "$PKG_SRC_SUBDIR/" ]]; then
	config_exec rm -rf "${MULE_LOCAL_SOFTWARE_ENV_DIR}/opt/$PKG_SRC_SUBDIR/"
fi

config_exec mv "$PKG_SRC_SUBDIR" "${MULE_LOCAL_SOFTWARE_ENV_DIR}/opt/"

config_exec cd "${MULE_LOCAL_SOFTWARE_ENV_DIR}/opt/${PKG_SRC_SUBDIR}"
config_exec ./install.sh

config_success
