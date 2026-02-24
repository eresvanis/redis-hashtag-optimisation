#!/usr/bin/env bash
# Run a Python script inside the Docker network so it can access cluster nodes
set -e

SCRIPT=$1
shift  # Remove first argument, rest are script arguments

# Get the network name
NETWORK=$(docker inspect redis-hashtag-optimisation-r72-7000-1 --format='{{range $k, $v := .NetworkSettings.Networks}}{{$k}}{{end}}')

# Run Python script in a temporary container on the same network
docker run --rm -i \
  --network="$NETWORK" \
  -v "$(pwd):/workspace" \
  -w /workspace \
  python:3.11-slim \
  bash -c "pip install -q --root-user-action=ignore redis>=5.0.0 && python $SCRIPT $*"

