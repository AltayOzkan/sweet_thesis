#! /bin/bash

source ./lib_install_helpers.sh ""

# Disable download information due to CI system which will stop putting out information
MULE_DOWNLOAD_QUIET=yes

PKG_NAME="NVHPC"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/opt/nvidia/hpc_sdk/Linux_x86_64/24.11/compilers/bin/nvfortran"
PKG_URL_SRC="https://developer.download.nvidia.com/hpc-sdk/24.11/nvhpc_2024_2411_Linux_x86_64_cuda_12.6.tar.gz"
# We manually set it here since it takes a considerable amount of time to do determine it automatically
PKG_SRC_SUBDIR="nvhpc_2024_2411_Linux_x86_64_cuda_12.6"
PKG_SRC_SHA512SUM="4a1cd26d8c03c1ece42c41a8ebbb1ccd15457fbfa1f65880d4f7da0f1863e50f9ce1dc566cb4cc10c5c2b27cdaeb6b3f811fdc5045c87325b9e39e7617eb272a"

config_setup

config_package $@

export NVHPC_INSTALL_DIR="${MULE_LOCAL_SOFTWARE_ENV_DIR}/opt/nvidia/hpc_sdk/"
export NVHPC_INSTALL_TYPE=single
export NVHPC_SILENT=true

echo "Installing in silent mode"
echo "This might take a while!"

config_exec ./install

# Activate environment in case it's not yet activated
activate_platform_env || echo "X"

type nvc || exit 1

config_success
