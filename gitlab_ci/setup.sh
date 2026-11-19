#! /bin/bash


./create_dockerfiles.py || exit 1

./create_gitlab_ci_yml.py || exit 1
