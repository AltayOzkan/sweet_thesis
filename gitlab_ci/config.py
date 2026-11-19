import os
import platform

# Which gitlab CI to use
#gitlab_ci_kind = 'gricad'
gitlab_ci_kind = 'inria'

if platform.node() == "time-x":
    gitlab_ci_kind = None

CONFIG = {
    # Prefix for all generated docker images
    "IMAGE_REGISTRY": "mule",

    # Reference branch used to generate local_software environment of the images
    "REF_BRANCH": "docker-build",
}

GITLAB_CI_DIR = os.path.dirname(os.path.abspath(__file__))
USER_CONFIG = f"{GITLAB_CI_DIR}/_config.py"
if os.path.isfile(USER_CONFIG):
    try:
        from _config import CONFIG as USER_CONFIG
        CONFIG = {**CONFIG, **USER_CONFIG}
    except:
        print("WARNING : error when reading user config file, ignored ...")
