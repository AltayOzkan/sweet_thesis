#! /bin/bash

function kill_test_container() {
    echo "Killing existing containers..."
    if [[ "$1" == "no_output" ]]; then
        docker stop test_run_ubu22-intelcurrent 2>&1 > /dev/null
        docker rm test_run_ubu22-intelcurrent 2>&1 > /dev/null
    else
        docker stop test_run_ubu22-intelcurrent
        docker rm test_run_ubu22-intelcurrent
    fi
}


kill_test_container no_output

trap "kill_test_container" INT

if [ ! -z "$1" ]; then 
    export GIT_BRANCH=$1
fi

if [ ! -z "$2" ]; then 
    export GIT_COMMIT=$2
fi

if [ "${CI_JOB_TOKEN}x" == "x" ]; then
    echo "You have to set 'CI_JOB_TOKEN' to access this private repository"
    exit 1
fi

docker run --name=test_run_ubu22-intelcurrent -i -t -d mule/ubu22-intelcurrent

docker exec test_run_ubu22-intelcurrent bash -c "mkdir dummy && cd dummy && git clone --branch $(git rev-parse --abbrev-ref HEAD) --depth 1 \"https://gitlab-ci-token:${CI_JOB_TOKEN}@gitlab.inria.fr/sweet/sweet.git\" repos_src || exit 1; cd repos_src || exit 1; echo \"RUN export GITLAB_CI=1\" && export GITLAB_CI=1; export GIT_CLONE_DIR=\"\$(pwd)\"; echo \"RUN export\" && export && echo \"RUN pwd\" && pwd && echo \"RUN ls -lh\" && ls -lh && echo \"RUN cd \"/docker_common_dir\"\" && cd \"/docker_common_dir\" && ln -s \"\$GIT_CLONE_DIR\" repos_src && echo \"RUN mv ./local_software_env_backup ./repos_src/local_software/env_default_intel\" && mv ./local_software_env_backup ./repos_src/local_software/env_default_intel && echo \"RUN cd repos_src\" && cd repos_src && echo \"RUN source ./activate.sh default_intel\" && source ./activate.sh default_intel && echo \"RUN ./tests/70_60_program_SWESphere2D_GATHERED_3_timetree/test.sh\" && ./tests/70_60_program_SWESphere2D_GATHERED_3_timetree/test.sh && echo \"FINISHED\"" || exit 1
kill_test_container
echo "FIN" || exit 1
