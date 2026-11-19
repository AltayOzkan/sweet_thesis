#! /bin/bash

SCRIPTDIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )



docker build --progress=plain --build-arg CI_JOB_TOKEN=${CI_JOB_TOKEN} -t mule/suse15.5-gcc12 "${SCRIPTDIR}/suse15.5-gcc12" $@
