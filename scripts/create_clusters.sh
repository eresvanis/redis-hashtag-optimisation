#!/usr/bin/env bash
set -e

# Get container IPs for Redis 7.2
IP_7000=$(docker inspect redis-hashtag-optimisation-r72-7000-1 --format='{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')
IP_7001=$(docker inspect redis-hashtag-optimisation-r72-7001-1 --format='{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')
IP_7002=$(docker inspect redis-hashtag-optimisation-r72-7002-1 --format='{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')

# Get container IPs for Redis 8.4
IP_7100=$(docker inspect redis-hashtag-optimisation-r84-7100-1 --format='{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')
IP_7101=$(docker inspect redis-hashtag-optimisation-r84-7101-1 --format='{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')
IP_7102=$(docker inspect redis-hashtag-optimisation-r84-7102-1 --format='{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')

# Create Redis 7.2 cluster
docker exec -i redis-hashtag-optimisation-r72-7000-1 redis-cli --cluster create \
  ${IP_7000}:7000 ${IP_7001}:7001 ${IP_7002}:7002 \
  --cluster-replicas 0 <<<"yes"

# Create Redis 8.4 cluster
docker exec -i redis-hashtag-optimisation-r84-7100-1 redis-cli --cluster create \
  ${IP_7100}:7100 ${IP_7101}:7101 ${IP_7102}:7102 \
  --cluster-replicas 0 <<<"yes"
