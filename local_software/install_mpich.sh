#! /bin/bash

source ./lib_install_helpers.sh ""

VERSION=4.3.0

PKG_NAME="MPICH"
PKG_INSTALLED_FILE="$MULE_LOCAL_SOFTWARE_ENV_DIR/lib/libmpich.so"
PKG_URL_SRC="mpich-${VERSION}.tar.gz"


unset F90
unset F90FLAGS


#
# Check if gfortran supports -fallow-argument-mismatch and enable it per default
#

if [[ -z "$FC" ]]; then
	# Use gfortran as default compiler
	FC=gfortran
fi

TMPDIR="$(mktemp -d)"
echo "" > "$TMPDIR/dummy.f90"

$FC -c -fallow-argument-mismatch "$TMPDIR/dummy.f90" -o "$TMPDIR/dummy.o" 2> /dev/null
if [[ $? -eq 0 ]]; then
	echo "$FC seems to support -fallow-argument-mismatch, using this per default"
	export FFLAGS="-fallow-argument-mismatch $FFLAGS"
	export FCFLAGS="-fallow-argument-mismatch $FCLAGS"
fi
rm -rf "${TMPDIR}"

config_setup

config_package $@

# Disable CUDA support (to avoid MPI gpu init error)
config_configure	\
	--enable-fortran \
	--enable-f90 \
	--enable-f08 \
	--without-cuda \
	--includedir="$MULE_LOCAL_SOFTWARE_ENV_DIR/include/mpich-${VERSION}"	\
	--enable-shared \
	--enable-cxx \
	--enable-fast=O2 \

config_make_default_install

config_success
