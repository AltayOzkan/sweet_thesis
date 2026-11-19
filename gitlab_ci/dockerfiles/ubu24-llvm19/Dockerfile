FROM docker.io/library/ubuntu:24.10
SHELL ["/bin/bash", "-c"]
ENV TZ=Europe/Paris

# Dummy CI job token - will be overwritten by command line argument --build-env
ARG CI_JOB_TOKEN
ENV CI_JOB_TOKEN=$CI_JOB_TOKEN

# Tell 'mule' that this creates the Docker image.
# This can be used to activate compile flags to enable generic binaries to use it also on other CI architectures.
ENV MULE_DOCKER_CREATION=1

RUN echo "Generic system information"\
    && echo ""                  \
    && echo "ls -lh"            \
    && ls -lh                   \
    && echo ""                  \
    && echo "/proc/cpuinfo"     \
    && cat /proc/cpuinfo        \
    && echo ""                  \
    && echo "uname -a"          \
    && uname -a                 \
    && echo ""                  \
    && echo "cat /etc/os-release"  \
    && cat /etc/os-release      \
    && echo "DONE"

RUN echo "Installing packages"  \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone \
    && apt-get -y update \
    && apt-get -y upgrade \
    && apt-get install -y -q git make bzip2 automake cmake python3 wget libssl-dev pkg-config libfreetype-dev libopengl-dev libglu1-mesa-dev libxext-dev curl libcurl4-openssl-dev clang-19 flang-19 libomp-19-dev bzip2 gcc gfortran \
    && apt-get clean -y \
    && apt-get autoremove -y \
    && echo "DONE"



RUN echo "Creating SRC directory to install software to"  \
    && mkdir -p "/docker_common_dir"   \
    && echo "FIN"

# Create non-root user 'mule'
RUN useradd mule -m -s /bin/bash
RUN chown mule "/docker_common_dir"
WORKDIR "/docker_common_dir"

# Switch to non-root user 'mule'
# Disabled to allow installing other packages later on
USER mule

RUN echo "Cloning SRC git repository" \
    && git clone --depth 1 --branch docker-build https://gitlab-ci-token:${CI_JOB_TOKEN}@gitlab.inria.fr/sweet/sweet.git "/docker_common_dir/repos_src" \
    && echo "FIN"


RUN echo "Installing local software with "install_miniconda.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_miniconda.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_mpich.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_mpich.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_hdf5_with_cmake.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_hdf5_with_cmake.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_netcdfc_with_cmake.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_netcdfc_with_cmake.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_netcdff_with_cmake.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_netcdff_with_cmake.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_miniconda.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_miniconda.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_fftw3.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_fftw3.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_mule.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_mule.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_shtns.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_shtns.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_shtns_python.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_shtns_python.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_sdl2.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_sdl2.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_scons.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_scons.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_mpich.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_mpich.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_eigen3.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_eigen3.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_lapack.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_lapack.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_numactl.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_numactl.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_libpfasst_debug.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_libpfasst_debug.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"


RUN echo "Installing local software with "install_xbraid.sh"" \
    && cd "/docker_common_dir/repos_src" \
    && . ./activate.sh default_llvm_19 \
    && cd local_software \
    && time   ./install_xbraid.sh \
    && rm -rf ./build_default_llvm_19 \
    && rm -rf ./src_cache \
    && echo "DONE"



RUN echo "Creating backup of installed environment..." \
    && mv "repos_src/local_software/env_default_llvm_19" "./local_software_env_backup" \
    && echo "DONE"

# Cleaning up things a little bit
RUN echo "Cleaning up..." \
    && rm -rf repos_src \
    && echo "DONE"

