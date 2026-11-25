#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="SHTNS"
# An explicit selection supports GCC/Clang hosts with an NVIDIA CUDA Toolkit.
# Retain the existing NVIDIA compiler default when no selection is provided.
if [[ -z "${SWEET_SPHERE2D_GPU}" ]]; then
    if [[ "$MULE_CXX_COMPILER" == "nvidia" ]]; then
        SWEET_SPHERE2D_GPU=enable
    else
        SWEET_SPHERE2D_GPU=disable
    fi
fi
case "$SWEET_SPHERE2D_GPU" in
    enable)
        if [[ ! -f "${CUDA_PATH}/include/cuda_runtime.h" || ! -x "${CUDA_PATH}/bin/nvcc" ]]; then
            echo "ERROR: CUDA_PATH must contain a CUDA Toolkit with include/cuda_runtime.h and bin/nvcc" >&2
            exit 1
        fi
        export PATH="${CUDA_PATH}/bin:${PATH}"
        PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libshtns_cuda_omp.a"
        ;;
    disable)
        PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libshtns.a"
        ;;
    *)
        echo "ERROR: SWEET_SPHERE2D_GPU must be enable or disable" >&2
        exit 1
        ;;
esac

PKG_URL_SRC="shtns-3.6-1.tar.gz"
#PKG_URL_SRC="shtns-3.7.3.tar.gz"

config_setup

config_package $@

CONFIGURE_EXTRA_FLAGS=""

# Also use special kernel compiler if $CC env variable is set
if [[ ! -z "$CC" ]]; then
	if [[ "$MULE_CXX_COMPILER" = "llvm" ]]; then
		echo "Using default system compiler to compile kernels due to accuracy issues if using llvm"
		CONFIGURE_EXTRA_FLAGS+=" --enable-kernel-compiler=gcc"
	elif [[ "$MULE_CXX_COMPILER" = "intel" ]]; then
		echo "Using default system compiler to compile kernels due to accuracy issues if using intel compiler"
		CONFIGURE_EXTRA_FLAGS+=" --enable-kernel-compiler=gcc"
	else
		CONFIGURE_EXTRA_FLAGS+=" --enable-kernel-compiler=$CC"
	fi
fi

if [[ "$SWEET_SPHERE2D_GPU" = "enable" ]]; then
	CONFIGURE_EXTRA_FLAGS+=" --enable-cuda --disable-hip"
else
	CONFIGURE_EXTRA_FLAGS+=" --disable-cuda --disable-hip"
fi


if [[ "$MULE_CXX_COMPILER" = "llvm" ]]; then
	export CFLAGS="$CFLAGS -fPIC"
fi
if [[ "$MULE_CXX_COMPILER" = "gcc" ]]; then
	export CFLAGS="$CFLAGS -fPIC"
fi
if [[ "$MULE_CXX_COMPILER" = "intel" ]]; then
	export CFLAGS="$CFLAGS -fPIC"
fi

if [[ "$SWEET_SPHERE2D_GPU" = "disable" ]]; then
	# Disable CUDA for non-NVIDIA builds.
	export CUDA_PATH=""
fi

if [[ "$MULE_CXX_COMPILER" = "llvmDISABLED" ]]; then
	export CFLAGS="$CFLAGS -O0"
fi

if [[ "$MULE_CXX_COMPILER" = "intelDISABLED" ]]; then
	export CFLAGS="$CFLAGS -O0"
fi

echo_info_hline
echo_info "SHTNS noOpenMP:"
# Python, no OpenMP

config_configure --disable-openmp $CONFIGURE_EXTRA_FLAGS
config_make_clean

if [[ "$MULE_CXX_COMPILER" = "llvmDISABLED" ]]; then
	# Only necessary if compiling kernels with llvm (instead of gcc)
	sed -i "s/-O3//" Makefile
	sed -i "s/-O2//" Makefile
	sed -i "s/-O1//" Makefile
fi
if [[ "$MULE_CXX_COMPILER" = "intelDISABLED" ]]; then
	# Only necessary if compiling kernels with llvm (instead of gcc)
	sed -i "s/-O3//" Makefile
	sed -i "s/-O2//" Makefile
	sed -i "s/-O1//" Makefile
fi

if [[ "$(uname -m)" =~ ^x86_64|i[3-6]86$ ]]; then
	echo "Switching to 'skylake' to avoid AVX-512 bugs"
	sed -i "s/=native/=skylake/" Makefile
fi

config_make_default_install


echo_info_hline
echo_info "SHTNS OpenMP:"
# Python, OpenMP
config_configure --enable-openmp $CONFIGURE_EXTRA_FLAGS
config_make_clean

if [[ "$MULE_CXX_COMPILER" = "llvmDISABLED" ]]; then
	sed -i "s/-O3//" Makefile
	sed -i "s/-O2//" Makefile
	sed -i "s/-O1//" Makefile
fi
if [[ "$MULE_CXX_COMPILER" = "intelDISABLED" ]]; then
	sed -i "s/-O3//" Makefile
	sed -i "s/-O2//" Makefile
	sed -i "s/-O1//" Makefile
fi

if [[ "$(uname -m)" =~ ^x86_64|i[3-6]86$ ]]; then
	echo "Switching to 'skylake' to avoid AVX-512 bugs"
	sed -i "s/=native/=skylake/" Makefile
fi

config_make_default_install

config_success


