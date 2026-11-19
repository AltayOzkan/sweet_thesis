#! /bin/bash

set -e

cd "$MULE_SOFTWARE_ROOT_DIR"

cd tutorials

./run_all_tutorials.sh

./run_cleanup.sh

