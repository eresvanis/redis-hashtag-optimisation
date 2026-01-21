#!/usr/bin/env bash
set -e
docker compose -f docker-compose.redis72.yml down -v
docker compose -f docker-compose.redis84.yml down -v
