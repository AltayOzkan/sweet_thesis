#! /usr/bin/env python3
import os
import test_environments as tenv
from config import CONFIG

REF_BRANCH = CONFIG["REF_BRANCH"]
IMAGE_REGISTRY = CONFIG["IMAGE_REGISTRY"]


#
# Docker image builders
#
for test_environment in tenv.test_environment_list:
    print(f"Setting up '{test_environment['id']}'")

    if True:
        dir_path = f"dockerfiles/{test_environment['docker_image_id']}/"
        print(f" + Dockerfile: '{dir_path}'")

        try:
            os.makedirs(dir_path)
        except Exception:
            pass

        content = f"""\
FROM {test_environment['docker_image_base_version']}
SHELL ["/bin/bash", "-c"]
ENV TZ=Europe/Paris

"""

        for key, value in test_environment["env"].items():
            content += f"""ENV {key}="{value}"\n"""

        content += f"""\
# Dummy CI job token - will be overwritten by command line argument --build-env
ARG CI_JOB_TOKEN
ENV CI_JOB_TOKEN=$CI_JOB_TOKEN

# Tell 'mule' that this creates the Docker image.
# This can be used to activate compile flags to enable generic binaries to use it also on other CI architectures.
ENV MULE_DOCKER_CREATION=1

{test_environment['runs_install_packages']}
"""

        content += f"""

RUN echo "Creating SRC directory to install software to"  \\
    && mkdir -p "{tenv.docker_work_dir}"   \\
    && echo "FIN"

# Create non-root user 'mule'
RUN useradd mule -m -s /bin/bash
RUN chown mule "{tenv.docker_work_dir}"
WORKDIR "{tenv.docker_work_dir}"

# Switch to non-root user 'mule'
# Disabled to allow installing other packages later on
USER mule

RUN echo "Cloning SRC git repository" \\
    && git clone --depth 1 --branch {REF_BRANCH} https://gitlab-ci-token:${{CI_JOB_TOKEN}}@gitlab.inria.fr/sweet/sweet.git "{tenv.docker_work_dir}/repos_src" \\
    && echo "FIN"

{test_environment['runs_install_local_software']}

RUN echo "Creating backup of installed environment..." \\
    && mv "repos_src/local_software/env_{test_environment["platform_id"]}" "./local_software_env_backup" \\
    && echo "DONE"

# Cleaning up things a little bit
RUN echo "Cleaning up..." \\
    && rm -rf repos_src \\
    && echo "DONE"

"""

        with open(f"{dir_path}/Dockerfile", "w", encoding="utf-8") as f:
            f.write(content)

    if True:
        docker_build_path = f"dockerfiles/docker_build_{test_environment['docker_image_id']}.sh"
        print(f" + Docker build script: './{docker_build_path}'")

        content = ""
        content += f"""\
#! /bin/bash

SCRIPTDIR=$( cd -- "$( dirname -- "${{BASH_SOURCE[0]}}" )" &> /dev/null && pwd )

"""
        if False:
            content += f"""
if [ "${{CI_JOB_TOKEN}}x" == "x" ]; then
    echo "You have to set 'CI_JOB_TOKEN' to access this private repository"
    exit 1
fi
"""
        content += f"""

docker build --progress=plain --build-arg CI_JOB_TOKEN=${{CI_JOB_TOKEN}} -t {IMAGE_REGISTRY}/{test_environment['id']} "${{SCRIPTDIR}}/{test_environment['docker_image_id']}" $@
"""
        with open(docker_build_path, "w", encoding="utf-8") as f:
            f.write(content)

        os.chmod(docker_build_path, 0o755)
