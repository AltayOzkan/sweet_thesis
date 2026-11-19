#! /bin/bash


for i in tests_docker_scripts/*.sh; do
	echo "Running '$i'"
	./$i $@ || exit 1
done
