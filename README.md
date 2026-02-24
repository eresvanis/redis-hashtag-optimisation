# Redis Cluster Hash Tag Optimization Benchmark

Benchmark suite demonstrating the performance impact of hash tag optimization in Redis Cluster (introduced in Redis 8.0).

## Overview

This repository helps you benchmark Redis Cluster performance, specifically focusing on how hash tag patterns affect KEYS and SCAN command performance.

**Key Finding**: Proper hash tag pattern usage can result in **1000-3000x performance improvements** in Redis 8.0+.

### What You'll Learn

- How hash tag optimization works in Redis Cluster
- The dramatic performance difference between optimized and non-optimized patterns
- How to structure your Redis keys for optimal cluster performance
- Real-world performance metrics with millions of keys

### The Optimization (Redis 8.0+)

**✅ Optimized Pattern** (no wildcard before hash tag):
```
app:eu:{user_12345}:*
```
→ Redis can target the specific node containing this user's data

**❌ Non-Optimized Pattern** (wildcard before hash tag):
```
app:eu:*{user_12345}*
```
→ Redis must scan ALL nodes in the cluster

## Prerequisites

- Docker and Docker Compose
- Bash shell
- At least 4GB of free RAM

## Quick Start

```bash
# 1. Start both Redis clusters (7.2 and 8.4)
bash scripts/up.sh && sleep 5 && bash scripts/create_clusters.sh

# 2. Load 5 million keys and run benchmarks
bash scripts/run_full_benchmark.sh 5000 1000

# 3. View results (displayed in terminal)

# 4. Clean up
bash scripts/down.sh
```

## Expected Results

With 5 million keys:

| Redis Version | Command | Optimized | Non-Optimized | Slowdown |
|---------------|---------|-----------|---------------|----------|
| **7.2** | SCAN | 12000ms | 14051ms | 1.2x |
| **8.4** | SCAN | **2.4ms** | 7612ms | **3119x** |
| **7.2** | KEYS | 347ms | 508ms | 1.5x |
| **8.4** | KEYS | **0.22ms** | 214ms | **980x** |

**Conclusion**: Redis 8.4 with optimized patterns is ~5000x faster than Redis 7.2!

## Detailed Usage

### Step-by-Step Manual Execution

#### 1. Start Clusters

```bash
bash scripts/up.sh
sleep 5
bash scripts/create_clusters.sh
```

This starts:
- **Redis 7.2 Cluster**: 3 nodes (ports 7000-7002)
- **Redis 8.4 Cluster**: 3 nodes (ports 7100-7102)

#### 2. Load Data

```bash
# Get container IPs
IP_7000=$(docker inspect redis-hashtag-optimisation-r72-7000-1 --format='{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')
IP_7100=$(docker inspect redis-hashtag-optimisation-r84-7100-1 --format='{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')

# Load 5M keys into Redis 7.2
bash scripts/run_in_network.sh scripts/load_data.py \
  --host $IP_7000 --port 7000 \
  --users 5000 --events-per-user 1000 \
  --pipeline 10000

# Load 5M keys into Redis 8.4
bash scripts/run_in_network.sh scripts/load_data.py \
  --host $IP_7100 --port 7100 \
  --users 5000 --events-per-user 1000 \
  --pipeline 10000
```

#### 3. Run Benchmarks

```bash
# Benchmark Redis 7.2
bash scripts/run_in_network.sh scripts/bench.py \
  --host $IP_7000 --port 7000 \
  --runs 10 --redis-version "7.2"

# Benchmark Redis 8.4
bash scripts/run_in_network.sh scripts/bench.py \
  --host $IP_7100 --port 7100 \
  --runs 10 --redis-version "8.4"
```

#### 4. Clean Up

```bash
bash scripts/down.sh
```

### Customization Options

#### Load Different Amounts of Data

```bash
# 1 million keys (1000 users × 1000 events)
bash scripts/run_full_benchmark.sh 1000 1000

# 10 million keys (10000 users × 1000 events)
bash scripts/run_full_benchmark.sh 10000 1000
```

#### Change Focus User or Region

```bash
bash scripts/run_in_network.sh scripts/bench.py \
  --host $IP_7000 --port 7000 \
  --runs 10 --redis-version "7.2" \
  --focus-user "user_99999" \
  --region "us"
```

#### Adjust Benchmark Runs

```bash
# Quick test (3 runs)
bash scripts/run_in_network.sh scripts/bench.py \
  --host $IP_7000 --port 7000 \
  --runs 3 --redis-version "7.2"

# Thorough test (20 runs)
bash scripts/run_in_network.sh scripts/bench.py \
  --host $IP_7000 --port 7000 \
  --runs 20 --redis-version "7.2"
```

## Understanding the Benchmarks

### Key Pattern Structure

The benchmarks use realistic key patterns:

**Key Format**: `app:region:{userId}:eventId`
**Example**: `app:eu:{user_12345}:event_00000001`

**Value Format**: `timestamp:activityType:payload`
**Example**: `1705843200:login:{"event_id":0}`

### What Gets Tested

Each benchmark tests four scenarios:

1. **KEYS command** with optimized pattern: `app:eu:{user_12345}:*`
2. **KEYS command** with non-optimized pattern: `app:eu:*{user_12345}*`
3. **SCAN command** with optimized pattern: `app:eu:{user_12345}:*`
4. **SCAN command** with non-optimized pattern: `app:eu:*{user_12345}*`

### Benchmark Output

Results include:
- Individual run times for all 10 runs
- Statistical summary (min, median, P95, max, mean)
- Performance comparison with slowdown factors
- Key insights highlighting performance differences

## Troubleshooting

### Containers won't start

```bash
# Remove old containers
docker ps -a | grep redis-hashtag-optimisation | awk '{print $1}' | xargs docker rm -f

# Clean up networks
docker network prune -f

# Try again
bash scripts/up.sh
```

### Cluster creation fails

```bash
# Check container status
docker ps | grep redis-hashtag-optimisation

# Check logs
docker logs redis-hashtag-optimisation-r72-7000-1
docker logs redis-hashtag-optimisation-r84-7100-1
```

### Connection errors

```bash
# Verify cluster health
docker exec redis-hashtag-optimisation-r72-7000-1 redis-cli -p 7000 cluster info
docker exec redis-hashtag-optimisation-r84-7100-1 redis-cli -p 7100 cluster info
```

## Best Practices for Redis Cluster

Based on these benchmarks, follow these rules:

### ✅ DO

- Place hash tags before wildcards: `{user_id}:*`
- Use specific prefixes: `app:region:{user_id}:*`
- Upgrade to Redis 8.0+ for optimization benefits
- Structure keys to enable hash tag optimization

### ❌ DON'T

- Put wildcards before hash tags: `*{user_id}*`
- Use patterns like: `prefix:*:{user_id}:*`
- Assume all pattern structures perform equally

## Architecture

- **Redis 7.2 Cluster**: 3 nodes (ports 7000-7002) - Before optimization
- **Redis 8.4 Cluster**: 3 nodes (ports 7100-7102) - With optimization
- **Hash Slots**: 16,384 slots distributed across nodes
- **Network**: Docker bridge network for inter-container communication
- **Data Persistence**: Disabled (appendonly and save disabled for performance)

## Repository Structure

```
.
├── docker-compose.redis72.yml    # Redis 7.2 cluster definition
├── docker-compose.redis84.yml    # Redis 8.4 cluster definition
├── scripts/
│   ├── up.sh                     # Start clusters
│   ├── down.sh                   # Stop clusters
│   ├── create_clusters.sh        # Initialize clusters
│   ├── load_data.py              # Load test data
│   ├── bench.py                  # Run benchmarks
│   ├── run_in_network.sh         # Execute scripts in Docker network
│   └── run_full_benchmark.sh     # Automated full benchmark
└── README.md
```

## How It Works

### Without Optimization (Redis 7.2 or bad patterns)

1. Client sends SCAN/KEYS request
2. Redis must query **ALL 3 nodes** in cluster
3. Each node scans its entire keyspace
4. Results merged and filtered
5. **Result**: 7-14 seconds for 5M keys

### With Optimization (Redis 8.0+ and good patterns)

1. Client sends SCAN/KEYS request with `{user_12345}`
2. Redis calculates: `CRC16("user_12345") % 16384 = slot_number`
3. Redis queries **ONLY the node** owning that slot
4. Single node returns results
5. **Result**: 2-3 milliseconds for 5M keys

## References

- [Redis Cluster Specification](https://redis.io/docs/reference/cluster-spec/)
- [Hash Tags Documentation](https://redis.io/docs/reference/cluster-spec/#hash-tags)
- [GitHub Issue #12754](https://github.com/redis/redis/issues/12754) - Hash tag optimization

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - See LICENSE file for details

