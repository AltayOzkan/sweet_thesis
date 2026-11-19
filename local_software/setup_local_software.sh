#! /bin/bash

#
# Install default software packages for the currently loaded
# platform ${MULE_PLATFORM_ID}
#
# This information is available in
#	"${MULE_PLATFORM_DIR}/local_software_default.sh"
#


source ./lib_install_helpers.sh "" || exit 1

if [ ! -e "$MULE_PLATFORM_DIR" ]; then
	echo_error ""
	echo_error "MULE LOCAL Platform directory '${MULE_PLATFORM_DIR}' not found"
	echo_error ""
	exit 1
fi

LOCAL_SOFTWARE_PLATFORM="${MULE_PLATFORM_DIR}/local_software_default.sh"
if [ ! -e "$LOCAL_SOFTWARE_PLATFORM" ]; then
	echo_error ""
	echo_error "ERROR: File '${LOCAL_SOFTWARE_PLATFORM}' not found"
	echo_error ""
	exit
fi


# Packages to install
PKGS=()
source "$LOCAL_SOFTWARE_PLATFORM"

echo_info "Installing packages: '${PKGS[@]}'"

for D in "${PKGS[@]}"; do
	./$D || exit 1

	echo_info "PROMPT_COMMAND='$PROMPT_COMMAND'"
	if [[ ! -z ${PROMPT_COMMAND+x} ]]; then
		echo_info "Executing PROMPT_COMMAND='$PROMPT_COMMAND'"
		for cmd in ${PROMPT_COMMAND/;/ }; do
			echo_info "START $cmd"
			eval $cmd
			echo_info "END $cmd"
		done
		echo_info "PROMPT_COMMAND='$PROMPT_COMMAND'"
	fi

	hash -r
done

echo_success_hline
echo_success "All software installed"
echo_success_hline

