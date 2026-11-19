#! /bin/bash

SCRIPTDIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )



docker build --progress=plain --build-arg CI_JOB_TOKEN=${CI_JOB_TOKEN} -t mule/deb12-gcc12 "${SCRIPTDIR}/deb12-gcc12" $@
