#! /bin/bash

source ./lib_install_helpers.sh ""

# Disable download information due to CI system which will stop putting out information
MULE_DOWNLOAD_QUIET=yes

PKG_NAME="NVHPC"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/opt/nvidia/hpc_sdk/Linux_x86_64/24.5/compilers/bin/nvfortran"
PKG_URL_SRC="https://developer.download.nvidia.com/hpc-sdk/24.5/nvhpc_2024_245_Linux_x86_64_cuda_12.4.tar.gz"
# We manually set it here since it takes a considerable amount of time to do determine it automatically
PKG_SRC_SUBDIR="nvhpc_2024_245_Linux_x86_64_cuda_12.4"
PKG_SRC_MD5SUM="018fd6a7a990915d58de30894cf6fa6c"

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
