#! /bin/bash



mapfile -t DOCKER_CONTAINERS < <(docker ps -a -q)
for ID in "${DOCKER_CONTAINERS[@]}"; do
    echo "docker rm -f $ID"
    docker rm -f $ID
done

mapfile -t DOCKER_IMAGES < <(docker images -q)
for ID in "${DOCKER_IMAGES[@]}"; do
    echo "docker rmi -f $ID"
    docker rmi -f $ID
done

echo "System prune..."
docker system prune -a -f

echo "Volume prune..."
docker volume prune -a -f

echo "Remaining docker images:"
docker images -a

echo "FIN"
