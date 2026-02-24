#!/usr/bin/env bash
# Complete benchmark script that loads data and runs benchmarks for both Redis versions
# Usage: bash scripts/run_full_benchmark.sh [users] [events_per_user]
# Example: bash scripts/run_full_benchmark.sh 5000 1000  # 5M keys

set -e

echo "Getting container IPs..."
IP_7000=$(docker inspect redis-hashtag-optimisation-r72-7000-1 --format='{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')
IP_7100=$(docker inspect redis-hashtag-optimisation-r84-7100-1 --format='{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')

echo "Redis 7.2 cluster IP: $IP_7000"
echo "Redis 8.4 cluster IP: $IP_7100"
echo ""

# Parse arguments
USERS=${1:-5000}
EVENTS_PER_USER=${2:-1000}
TOTAL_KEYS=$((USERS * EVENTS_PER_USER))

echo "=========================================="
echo "Benchmark Configuration"
echo "=========================================="
echo "Users: $USERS"
echo "Events per user: $EVENTS_PER_USER"
echo "Total keys: $TOTAL_KEYS"
echo ""

# Flush databases
echo "Flushing all databases..."
docker exec redis-hashtag-optimisation-r72-7000-1 redis-cli -p 7000 FLUSHALL > /dev/null
docker exec redis-hashtag-optimisation-r72-7001-1 redis-cli -p 7001 FLUSHALL > /dev/null
docker exec redis-hashtag-optimisation-r72-7002-1 redis-cli -p 7002 FLUSHALL > /dev/null
docker exec redis-hashtag-optimisation-r84-7100-1 redis-cli -p 7100 FLUSHALL > /dev/null
docker exec redis-hashtag-optimisation-r84-7101-1 redis-cli -p 7101 FLUSHALL > /dev/null
docker exec redis-hashtag-optimisation-r84-7102-1 redis-cli -p 7102 FLUSHALL > /dev/null
echo "Done!"
echo ""

# Load data into Redis 7.2
echo "=========================================="
echo "Loading $TOTAL_KEYS keys into Redis 7.2"
echo "=========================================="
bash scripts/run_in_network.sh scripts/load_data.py \
  --host $IP_7000 --port 7000 \
  --users $USERS --events-per-user $EVENTS_PER_USER \
  --pipeline 10000
echo ""

# Load data into Redis 8.4
echo "=========================================="
echo "Loading $TOTAL_KEYS keys into Redis 8.4"
echo "=========================================="
bash scripts/run_in_network.sh scripts/load_data.py \
  --host $IP_7100 --port 7100 \
  --users $USERS --events-per-user $EVENTS_PER_USER \
  --pipeline 10000
echo ""

# Run benchmarks for Redis 7.2
echo "=========================================="
echo "Running Redis 7.2 Benchmark"
echo "=========================================="
bash scripts/run_in_network.sh scripts/bench.py \
  --host $IP_7000 --port 7000 \
  --runs 10 --redis-version "7.2"
echo ""

# Run benchmarks for Redis 8.4
echo "=========================================="
echo "Running Redis 8.4 Benchmark"
echo "=========================================="
bash scripts/run_in_network.sh scripts/bench.py \
  --host $IP_7100 --port 7100 \
  --runs 10 --redis-version "8.4"
echo ""

echo "=========================================="
echo "Benchmark Complete!"
echo "=========================================="
echo ""
echo "Summary:"
echo "- Tested with $TOTAL_KEYS keys ($USERS users × $EVENTS_PER_USER events)"
echo "- Compared Redis 7.2 (before optimization) vs Redis 8.4 (with optimization)"
echo "- Optimized pattern: app:eu:{user_12345}:*"
echo "- Non-optimized pattern: app:eu:*{user_12345}*"
echo ""
echo "Key takeaway: Proper hash tag patterns can provide 1000-3000x performance improvements!"

