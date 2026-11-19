#! /bin/bash

source ./lib_install_helpers.sh ""

# Setup environment in case it has been missed (e.g. Conda was installed right before)
if [[ -e "${MULE_PYTHON_VENV_DIR}/bin/activate" ]]; then
	source "${MULE_PYTHON_VENV_DIR}/bin/activate" || exit 1
fi

# Assume that GCC compiler is always available on system
if [[ -z "${LLVM_CC+x}" ]]; then
	export CC=gcc
else
	export CC="$LLVM_CC"
fi

if [[ -z "${LLVM_CXX+x}" ]]; then
	export CXX=g++
else
	export CXX="$LLVM_CXX"
fi


echo "==="
echo "These are the compilers used for LLVM compilation. You can override them by setting LLVM_CC and LLVM_CXX"
echo "==="
echo "CC: ${CC}"
echo "CXX: ${CXX}"
echo "==="

PKG_NAME="llvm"
LLVM_BUILD_DIR="${MULE_LOCAL_SOFTWARE_BUILD_DIR}/llvm_build"

if [[ -e "${MULE_LOCAL_SOFTWARE_ENV_DIR}/bin/clang" ]]; then
	echo_warning "LLVM already installed - skipping"
	exit
fi

if [[ ! -e "${LLVM_BUILD_DIR}" ]]; then
	git clone --depth=1  --branch "release/20.x" https://github.com/llvm/llvm-project.git "${LLVM_BUILD_DIR}" || exit 1
fi

cd "${LLVM_BUILD_DIR}" || exit 1

CMAKE_FLAGS=""

if [[ "${MULE_PLATFORM_ID}" = "gitlab_ci" ]]; then
	#CMAKE_FLAGS="-DLLVM_PARALLEL_LINK_JOBS=1"
	#echo "Detected CI system:  Reduce to using only one linker job (out of memory problem)"
	# It's not set to 1 per default
	echo "."
fi


echo ""
echo "Show free memory - LLVM build is memory intensive"
free -h

mkdir -p build

echo ""
echo "Starting configuration"

# Make build process circumvent known issues
export CXXFLAGS="-Wno-error=dangling-reference $CXXFLAGS"
export CXXFLAGS="-Wno-error=stringop-overflow $CXXFLAGS"


. /etc/os-release
case $ID in
	ubuntu)
		echo "This is Ubuntu!"
		dpkg -s binutils-dev || echo "WARNING!!! Package 'binutils-dev' required !!!"
		;;

	*)
		echo "TODO."
esac

set -o xtrace

echo ""
echo "Hints on errors:"
echo ""
echo "Related to 'tools/llvm-mt/cmake_install.cmake', uncomment the lines"
echo ""

cmake \
	-B "build" \
	-S ./llvm \
	-G "Unix Makefiles" \
	-DCMAKE_BUILD_TYPE=Release \
	"-DCMAKE_INSTALL_PREFIX=${MULE_LOCAL_SOFTWARE_ENV_DIR}" \
	-DCMAKE_CXX_STANDARD=17 \
	-DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
	-DCMAKE_CXX_LINK_FLAGS="-Wl,-rpath,$LD_LIBRARY_PATH" \
	-DFLANG_ENABLE_WERROR=ON \
	-DLLVM_ENABLE_ASSERTIONS=ON \
	-DLLVM_TARGETS_TO_BUILD=host \
	-DLLVM_BINUTILS_INCDIR=/usr/include \
	-DLLVM_LIT_ARGS=-v \
	-DLLVM_PARALLEL_LINK_JOBS=1 \
	-DLLVM_ENABLE_PROJECTS="clang;mlir;flang;openmp" \
	-DLLVM_ENABLE_RUNTIMES="compiler-rt" \
	${CMAKE_FLAGS} \

set +o xtrace

echo ""
echo "Starting build"
cmake --build "build" -j || exit 1
cmake --install "build" -j || exit 1

config_success

