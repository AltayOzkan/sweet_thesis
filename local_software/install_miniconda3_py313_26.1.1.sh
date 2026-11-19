#! /bin/bash

source ./lib_install_helpers.sh ""

PKG_NAME="Miniconda"
PKG_INSTALLED_FILE="${MULE_PYTHON_VENV_DIR}/bin/activate"
#FILENAME="Miniconda3-py39_4.12.0-Linux-x86_64.sh"
FILENAME="Miniconda3-py313_26.1.1-1-Linux-x86_64.sh"
PKG_URL_SRC="https://www.martin-schreiber.info/pub/sweet_local_software/${FILENAME}"
PKG_SRC_SHA512SUM="f2a7b34f449964114635e770bdcc17066642a5a36a06383868317e84ee8e8a3433dfbeab0ea704c7d26ab6f8a3be2e4c748fc217106f0bde1d3609f8e17822c8"

if [ "`uname`" == "Darwin" ]; then
	echo_error_hline
	echo_error "Miniconda is not required on MacOSX with homebrew, see INSTALL_MACOSX"
	echo_error_hline
	return
fi

config_setup

config_package $@

INSTALLER_BIN="$MULE_LOCAL_SOFTWARE_SRC_DIR/$FILENAME"

echo_info "Running Miniconda installer..."
sh "${INSTALLER_BIN}" -b -u -p "${MULE_PYTHON_VENV_DIR}" || exit 1


# Use sourcefunction to avoid arguments propagating through
sourcefunction() {
    source "${MULE_PYTHON_VENV_DIR}/bin/activate" || exit 1
}
sourcefunction

echo "pip3 install"
pip3 install matplotlib numpy sympy scipy netcdf4 || exit 1

echo
echo "Installation of Miniconda finished"
echo
