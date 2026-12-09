#!/usr/bin/env bash
# Build the image and open a shell in a container with the repo mounted.
# Usage: scripts/docker-run.sh [command...]
set -e
cd "$(dirname "$0")/.."
docker build -t team-sdn .
docker_args=(--rm -it --privileged \
    -v /lib/modules:/lib/modules:ro \
    -v "$PWD/topology:/app/topology" \
    -v "$PWD/scripts:/app/scripts" \
    -v "$PWD/results:/app/results")
if [[ -n "${DISPLAY:-}" ]]; then
    docker_args+=(-e "DISPLAY=$DISPLAY")
    if [[ -d /tmp/.X11-unix ]]; then
        docker_args+=(-v /tmp/.X11-unix:/tmp/.X11-unix)
    fi
fi
docker run "${docker_args[@]}" team-sdn "${@:-bash}"
