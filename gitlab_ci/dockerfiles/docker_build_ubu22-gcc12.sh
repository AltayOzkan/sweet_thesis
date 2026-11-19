#! /bin/bash

SCRIPTDIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )



docker build --progress=plain --build-arg CI_JOB_TOKEN=${CI_JOB_TOKEN} -t mule/ubu22-gcc12 "${SCRIPTDIR}/ubu22-gcc12" $@
