#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="Miniconda"
PKG_INSTALLED_FILE="$MULE_PYTHON_VENV_DIR/bin/activate"
FILENAME="Miniconda3-py39_4.12.0-Linux-x86_64.sh"
PKG_URL_SRC="https://www.martin-schreiber.info/pub/sweet_local_software/$FILENAME"
PKG_SRC_MD5SUM="7843dd7d0a2c53b0df37ca8189672992"

if [ "`uname`" == "Darwin" ]; then
	echo_error_hline
	echo_error "Miniconda is not required on MacOSX with homebrew, see INSTALL_MACOSX"
	echo_error_hline
	return
fi


config_setup

config_package $@

INSTALLER="$MULE_LOCAL_SOFTWARE_SRC_DIR/$FILENAME"

echo_info "Running Miniconda installer..."
sh "${INSTALLER}" -b -u -p ${MULE_PYTHON_VENV_DIR} || exit 1

. ${MULE_PYTHON_VENV_DIR}/bin/activate || exit 1

echo "Upgrading pip"
pip install --upgrade pip setuptools || exit 1
pip install matplotlib numpy sympy scipy netcdf4 || exit 1

echo
echo "Installation of Miniconda finished"
echo
