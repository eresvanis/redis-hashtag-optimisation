#!/usr/bin/env bash
set -e
docker compose -f docker-compose.redis72.yml up -d
docker compose -f docker-compose.redis84.yml up -d
