#
# This file can only be included. It sets up the environment for a given platform.
#
# The first argument to this script can be:
#
# - [empty]: No argument will autodetect the platform
#
# - 'auto': Used to autodetect the platform
#
# - [platform_id]: The platform ID itself to avoid autodetection
#
#
# The environment variable
# 'MULE_PLATFORM_ID' can be also set for manually choosing the right platform
#

CHANGE_PLATFORM_PWD="$(pwd)"

if [ -z "$MULE_SOFTWARE_ROOT_DIR" ]; then
	echo "********************************************************************************"
	echo "* ERROR: MULE_SOFTWARE_ROOT_DIR environment variables missing!"
	echo "********************************************************************************"
	return 1
fi


PROG_ARG_PLATFORM_ID=""
ENV_VAR_PLATFORM_ID=""

if [[ $# -ge 1 ]]; then
	if [[ "#$1" != "#" && "#$1" != "#auto" ]]; then
		PROG_ARG_PLATFORM_ID="$1"
	elif [[ ! -z "${MULE_PLATFORM_ID+x}" && "#$1" != "#auto" ]]; then
		ENV_VAR_PLATFORM_ID="$MULE_PLATFORM_ID"
	fi
fi

if [[ ! -z "${PROG_ARG_PLATFORM_ID}" ]]; then

	#
	# Parameter of this script
	#
	echo_info_hline
	echo_info "                   Mode: manual: $0 $PROG_ARG_PLATFORM_ID"
	echo_info_hline

	# Check if the absolute path was provided (relative to the software root directory)
	# e.g.
	# . ./activate.sh platforms/90_default_gcc
	PLATFORM_ENV_VARS=$(eval echo "${MULE_SOFTWARE_ROOT_DIR}/${PROG_ARG_PLATFORM_ID}/env_vars.sh")
	if [ -e "${PLATFORM_ENV_VARS}" ]; then

		# We found it, now we extract the filename
		export MULE_PLATFORM_ID="${PROG_ARG_PLATFORM_ID}"
		export MULE_PLATFORM_ID=$(basename "${MULE_PLATFORM_ID}")

		export MULE_PLATFORM_DIR="$(eval echo "${MULE_SOFTWARE_ROOT_DIR}/${PROG_ARG_PLATFORM_ID}/")"

		# Remove leading 2 digits and _ if it exists
		if [[ "${MULE_PLATFORM_ID}" =~ ^[0-9]{2}_.* ]]; then
			export MULE_PLATFORM_ID="${MULE_PLATFORM_ID:3}"
		fi

	else

		# Handle case where platform id was provided without digits
		# e.g.
		# . ./activate.sh default_gcc
		PLATFORM_ENV_VARS=$(eval echo "${MULE_SOFTWARE_ROOT_DIR}/platforms/"??"_${PROG_ARG_PLATFORM_ID}/env_vars.sh")
		if [ -e "${PLATFORM_ENV_VARS}" ]; then
			export MULE_PLATFORM_ID="${PROG_ARG_PLATFORM_ID}"
			export MULE_PLATFORM_DIR="$(eval echo "${MULE_SOFTWARE_ROOT_DIR}/platforms/"??"_${MULE_PLATFORM_ID}/")"

		else

			# e.g.
			# . ./activate.sh 90_default_gcc
			# Handle case where platform id was provided with leading digits
			PLATFORM_ENV_VARS=$(eval echo "${MULE_SOFTWARE_ROOT_DIR}/platforms/${PROG_ARG_PLATFORM_ID}/env_vars.sh")

			if [ ! -e "${PLATFORM_ENV_VARS}" ]; then
				echo_error "File '${PLATFORM_ENV_VARS}' not found!"
				return 1
			fi

			# Remove digits
			export MULE_PLATFORM_ID="${PROG_ARG_PLATFORM_ID:3}"
			export MULE_PLATFORM_DIR="$(eval echo "${MULE_SOFTWARE_ROOT_DIR}/platforms/${PROG_ARG_PLATFORM_ID}/")"
		fi
	fi

	source "$PLATFORM_ENV_VARS"

elif [[ ! -z "${ENV_VAR_PLATFORM_ID}" ]]; then

	#
	# Environment variable "$MULE_PLATFORM_ID"
	#

	echo_info_hline
	echo_info "                   Mode: manual: MULE_PLATFORM_ID (=${MULE_PLATFORM_ID})"
	echo_info_hline

	PLATFORM_ENV_VARS=$(eval echo "${MULE_SOFTWARE_ROOT_DIR}/platforms/"??"_$MULE_PLATFORM_ID/env_vars.sh")

	source "$PLATFORM_ENV_VARS"

	export MULE_PLATFORM_DIR="$(eval echo "${MULE_SOFTWARE_ROOT_DIR}/platforms/"??"_${MULE_PLATFORM_ID}/")"

else

	echo_info_hline
	echo_info "                   Mode: Autodetect"
	echo_info_hline

	#
	# Use python code to detect hardware.
	#
	# Note, that this is not required on cluster nodes,
	# since MULE_PLATFORM_ID will be used to avoid this autodetection.
	#
	function load_this_platform {

		if [ ! -e "job_platform_autodetect.py" ]; then
			echo_warning "Warning: 'job_platform_autodetect.py' not found in ${PWD}"
			return 1
		fi
		# Automagic detection here if called from terminal
		echo -en "import sys\nimport job_platform_autodetect\nsys.exit(0 if job_platform_autodetect.autodetect() else 1)" | /usr/bin/env python3 && return 0

		# Platform not detected
		return 1
	}

	#
	# Try with autodetection of platforms
	#
	for i in ${MULE_SOFTWARE_ROOT_DIR}/platforms/??_*; do
		# Test whether it's really a proper platform directory and no leftover (including __pycache__)
		if [[ ! -e "$i/job_platform_autodetect.py" ]]; then
			echo "'$i/job_platform_autodetect.py' not found, but platform directory exists"
			continue
		fi

		cd "$i"
		load_this_platform
		if [ $? -eq 0 ]; then
			p=$(basename "$i")
			p=${p/??_/}
			export MULE_PLATFORM_ID="$p"
			source "$i/env_vars.sh" || return 1
			break
		fi
	done
  export MULE_PLATFORM_DIR="$(eval echo "${MULE_SOFTWARE_ROOT_DIR}/platforms/"??"_${MULE_PLATFORM_ID}/")"
fi


cd "$CHANGE_PLATFORM_PWD"

if [ -z "${MULE_PLATFORM_ID}" ]; then
	echo_error_hline
	echo_error "INTERNNAL ERROR: No platform detected!!!"
	echo_error_hline
	exit 1
fi

echo_info "               Using platform: '${MULE_PLATFORM_ID}'"
echo_info "      Platform mule directory: '${MULE_PLATFORM_DIR}'"


echo_success_hline
echo_success "Platform changed to '${MULE_PLATFORM_ID}'"
echo_success_hline
