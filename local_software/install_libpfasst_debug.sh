#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="libpfasst"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libpfasst.a"
PKG_URL_SRC="libpfasst_sweet_2021_11_17.tar.bz2"

config_setup

config_package $@

if [ -z "$MULE_MPIFC" ]; then
	echo_error_exit "MULE_MPIFC environment variable must be set for libpfasst compilation, see platform configuration"
fi

# Add an empty line to avoid other problems
echo "" >> Makefile.local

# Use SWEET's default Fortran compiler
echo "FC = ${MULE_MPIFC}" >> Makefile.local


#
# Check if gfortran supports -fallow-argument-mismatch and enable it per default
#

if [ "$MULE_FC_COMPILER" = "gcc" ]; then
	TMPDIR="$(mktemp -d)"
	echo "" > "$TMPDIR/dummy.f90"
	$MULE_MPIFC -c -fallow-argument-mismatch "$TMPDIR/dummy.f90" -o "$TMPDIR/dummy.o" 2> /dev/null
	if [[ $? -eq 0 ]]; then
		echo "$MULE_MPIFC seems to support -fallow-argument-mismatch, using this per default"
		echo "FFLAGS += -fallow-argument-mismatch" >> Makefile.local
	fi
fi

# DO NOT UNCOMMENT THIS, since linux cluster reuses the TMPDIR for creating a temporary file
#rm -rf "${TMPDIR}"
#

if [[ "$MULE_FC_COMPILER" = "llvm" ]]; then
	sed "s/-ffree-line-length-none//" -i Makefile.local
	sed "s/-fbacktrace//" -i Makefile.local
	sed "s/-fcheck=all//" -i Makefile.local
	sed "s/-ffpe-trap=invalid,zero,overflow//" -i Makefile.local
	sed "s/-fbounds-check//" -i Makefile.local

	echo "FFLAGS += -O2" >> Makefile.local
fi

if [ "$MULE_FC_COMPILER" = "intel" ]; then
	# Intel compiler pauses with -O3, hence we add -O2 to the FFLAGS
	echo "FFLAGS += -O2" >> Makefile.local

	# Specify module output path to be in ./include
	echo "FFLAGS += -module \"$(pwd)/include\"" >> Makefile.local
fi


# DO NOT UNCOMMENT THIS, since linux cluster reuses the TMPDIR for creating a temporary file
#rm -rf "${TMPDIR}"

if [[ "$MULE_FC_COMPILER" = "llvm" ]]; then
	sed "s/-ffree-line-length-none//" -i Makefile.local
fi

# Disable LTO since this doesn't work on all platforms
echo "LDFLAGS += -fno-lto" >> Makefile.local

# Activate FFTW
echo "USE_FFTW = TRUE" >> Makefile.local

# Activate Verbose make
echo "MKVERBOSE = TRUE" >> Makefile.local

INCDIR="$MULE_LOCAL_SOFTWARE_ENV_DIR/include/"
mkdir -p "${INCDIR}"

INCDIR_LIBPFASST="$MULE_LOCAL_SOFTWARE_ENV_DIR/include/libpfasst/"
mkdir -p "${INCDIR_LIBPFASST}"

# Add SWEET's include directory
echo "FFLAGS += -I$INCDIR -I$INCDIR_LIBPFASST" >> Makefile.local

# Add LDFLAGS for FFTW
echo "LDFLAGS += -I$INCDIR -I$INCDIR_LIBPFASST" >> Makefile.local

# Set to true to get Debug version
if true; then
	TMPFILE=$(mktemp) || exit 1
	cp Makefile.local "${TMPFILE}" || exit 1
	echo "DEBUG = TRUE" > Makefile.local
	echo "" >> Makefile.local
	cat "${TMPFILE}" >> Makefile.local
fi


echo_info "Executing 'make clean'..."
config_exec make clean

config_exec make

echo_info "Installing..."

# Copy modules and change this path if necessary
echo_info cp -v -f ./include/*mod "$INCDIR_LIBPFASST"
cp -v -f ./include/*mod "$INCDIR_LIBPFASST" || echo_error_exit "Failed to install .mod files"

# Copy static library
mkdir -p "$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/"
echo_info cp -v -f "./lib/libpfasst.a" "$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/"
cp -v -f "./lib/libpfasst.a" "$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/" || echo_error_exit "Failed to install libpfasst.a files"


config_success
