#! /bin/bash

for image in $(docker images --format "{{.Repository}}:{{.Tag}}"); do
    docker push $image
done