#! /bin/bash

source ./lib_install_helpers.sh ""

# Disable download information due to CI system which will stop putting out information
MULE_DOWNLOAD_QUIET=yes

PKG_NAME="IntelOneAPI"
PKG_INSTALLED_FILE="${MULE_LOCAL_SOFTWARE_ENV_DIR}/intel/setvars.sh"
PKG_URL_SRC="https://registrationcenter-download.intel.com/akdlm/IRC_NAS/b7f71cf2-8157-4393-abae-8cea815509f7/intel-oneapi-hpc-toolkit-2025.0.1.47_offline.sh"
# We manually set it here since it takes a considerable amount of time to do determine it automatically
PKG_SRC_MD5SUM="1db9384ba646587941f568ae384746d9"


config_setup || exit 1

config_package $@ || exit 1

echo_info "================================================================================"
echo_info "In this installer fails claiming it's already installed, you can remove ~/intel/"
echo_info "================================================================================"

config_exec sh "${MULE_LOCAL_SOFTWARE_SRC_DIR}/intel-oneapi-hpc-toolkit-2025.0.1.47_offline.sh" -a --silent --cli --eula accept --install-dir "${MULE_LOCAL_SOFTWARE_ENV_DIR}/intel" || exit 1

config_success

