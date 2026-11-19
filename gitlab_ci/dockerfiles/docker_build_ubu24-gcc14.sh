#! /bin/bash

SCRIPTDIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )



docker build --progress=plain --build-arg CI_JOB_TOKEN=${CI_JOB_TOKEN} -t mule/ubu24-gcc14 "${SCRIPTDIR}/ubu24-gcc14" $@
