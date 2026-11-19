#! /bin/false

#
# Brief description
# =================
#
# This script is used to activate the MULE software environment.
#
# To activate it, in bash use
#    $ source activate.sh
#
# This environment will be set up at
# ${MULE_SOFTWARE_ROOT_DIR}/local_software/env_[platform]/
#

#
# Used input environment variables
# ================================
#
# - MULE_PRE_ACTIVATE_COMMAND:
# 	These commands are executed before the environment is activated.
#	Multiple commands can be separated by a semicolon.
#
# - MULE_POST_ACTIVATE_COMMAND:
#	These commands are executed after the environment is activated.
#	Multiple commands can be separated by a semicolon.
#

#
# Loading environment specific for particular computer
# ====================================================
#
# Sometimes, it is desirable to hard-code some environment variables
# only on a particular computer.
#
# You can create a file `mule_local_platform.conf` in the software
# root directory (typically one level up) to set up some default
# variables. This file will be ignored by default in the git repository.
#
# E.g., you can set in the file
# ```
# 	export MULE_PLATFORM_ID=default_llvm
# ```
# to always load the 'default_llvm' platform for this source.
#


#
# Exported environment variables
# ======================================================================
# This script sets up some default variables that can be used
# also by other (installer) scripts.
#
# MULE_LOCAL_SOFTWARE_DIR:
#	Directory of this script.
#	Example: `/home/foo/workspace/schweinshaxe/local_software/`
#
# MULE_SOFTWARE_ROOT_DIR:
#	Root directory of the software.
#	Example: `/home/foo/workspace/schweinshaxe/`
#
# MULE_SOFTWARE_ROOT_DIR:
#	Root directory of the MULE software.
#	Example: `/home/foo/workspace/schweinshaxe/mule/`
#
# MULE_LOCAL_SOFTWARE_COMPILE_NUM_JOB_LIMITATION:
#	Maximum number of jobs to be used for local_software compilation.
#	Example: `-1` which will use all available cores
#
# MULE_LOCAL_SOFTWARE_SRC_DIR:
#	Location of source tar balls
#	Example: `/home/foo/workspace/schweinshaxe/local_software/src_cache/`
#
# MULE_LOCAL_SOFTWARE_BUILD_DIR:
#	Location of build directory
#	Example: `/home/foo/workspace/schweinshaxe/local_software/build_[platform]/`
#
# MULE_LOCAL_SOFTWARE_ENV_DIR:
#	Location of actual environment
#	Example: `/home/foo/workspace/schweinshaxe/local_software/env_[platform]/`
#

# It might have been already set. Then we don't overwrite it
if [[ -z "${MULE_BACKDIR}" ]]; then
	MULE_BACKDIR="$(pwd)"
fi


# Location of this script
export MULE_LOCAL_SOFTWARE_DIR="$(dirname "${BASH_SOURCE[0]}")"

# Get full path
export MULE_LOCAL_SOFTWARE_DIR=$(realpath "${MULE_LOCAL_SOFTWARE_DIR}")

# Change to the local_software directory
cd "${MULE_LOCAL_SOFTWARE_DIR}"

source "lib_activate.sh"


# Cope with 'set -e'
VAR=0
test_mule_already_loaded || VAR=1

setup_echo_helpers

if [[ $VAR -ne 0 ]]; then

	if [[ $# -eq 0 ]]; then
		echo_info "Won't reload environment since platform is not specified."
		echo_info "You can also first, unload it with 'source activate.sh unload'."
		cd "${MULE_BACKDIR}"
		return 1
	fi

	if [[ "#${1}" == "#${MULE_PLATFORM_ID}" ]]; then
		echo_info "Requested platform already loaded => skipping."
		cd "${MULE_BACKDIR}"
		return 0
	else
		if [[ "#${1}" != "#unload" ]]; then
			echo_info "Some platform specified => unloading environment first."
			mule_unload_environment

			# Backing up again all environment variables
			mule_backup_environment

			# Now we activate it
			source activate.sh $@

			cd "${MULE_BACKDIR}"
			return
		fi
	fi
fi

test_using_bash || return 1

test_activate_script_was_included || exit 1

# Remove MULE environment if 'unload' parameter is specified
if [[ $# -ge 1 ]]; then
	if [[ "#${1}" = "#unload" ]]; then
		mule_unload_environment
		return
	fi
fi

# Back up all environment variables
mule_backup_environment

setup_mule_basic_environment

mule_load_local_conf

# Load actual environment
setup_mule_platform $@ || return 1

if [[ $? -ne 0 ]]; then
	# Cleanup environment if platform specific parts failed
	mule_unload_environment
	return 1
fi

# Call a command after all the activation
if [ ! -z "${MULE_PRE_ACTIVATE_COMMAND+x}" ]; then
	eval ${MULE_PRE_ACTIVATE_COMMAND}
	export MULE_PRE_ACTIVATE_COMMAND=""
fi

setup_mule_platform_environment

# Activate miniconda environment if available
setup_miniconda_environment_prompt_command

setup_shell_prompt_prefix

# Call a command after all the activation
if [ ! -z "${MULE_POST_ACTIVATE_COMMAND+x}" ]; then
	eval ${MULE_POST_ACTIVATE_COMMAND}
	export MULE_POST_ACTIVATE_COMMAND=""
fi

echo_success_hline
echo_success "MULE SOFTWARE environment setup successfully"
echo_success_hline

# Change back to original directory
cd "${MULE_BACKDIR}" || return 1

