#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="SHTNS_python"

PYTHONVERSION=$(python3 -c "import sys;print(str(sys.version_info.major)+\".\"+str(sys.version_info.minor),end='')")
PKG_INSTALLED_FILE="$(ls -1 ${MULE_PYTHON_VENV_DIR}/lib/python*/site-packages/shtns.py 2>/dev/null | head -n 1)"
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

if [[ "$MULE_CXX_COMPILER" = "nvidia" ]]; then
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

if [[ "$MULE_CXX_COMPILER" != "nvidia" ]]; then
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
echo_info "SHTNS Python OpenMP:"
config_configure --enable-openmp $CONFIGURE_EXTRA_FLAGS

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

cat > pyproject.toml <<'PYPROJECT'
[build-system]
requires = ["setuptools", "wheel", "numpy"]
build-backend = "setuptools.build_meta"
PYPROJECT

config_exec pip uninstall -y shtns || echo_info "(ignored)"
config_exec pip install . || echo_error_exit "Failed to install"

cd "$MULE_LOCAL_SOFTWARE_DIR"

echo_info_hline
echo_info "Running Test 1..."
config_exec ./tests/shtns_test_1.py

echo_info_hline
echo_info "Running Test 2..."
config_exec ./tests/shtns_test_2.py

config_success

