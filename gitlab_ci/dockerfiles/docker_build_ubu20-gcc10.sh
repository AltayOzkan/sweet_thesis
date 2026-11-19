#! /bin/bash

SCRIPTDIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )



docker build --progress=plain --build-arg CI_JOB_TOKEN=${CI_JOB_TOKEN} -t mule/ubu20-gcc10 "${SCRIPTDIR}/ubu20-gcc10" $@
