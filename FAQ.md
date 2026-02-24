# Frequently Asked Questions

## General Questions

### What is this benchmark about?

This benchmark demonstrates the performance impact of hash tag optimization in Redis Cluster, introduced in Redis 8.0. It shows how proper pattern usage can result in 1000-3000x performance improvements for KEYS and SCAN commands.

### Do I need this if I'm not using Redis Cluster?

No. This optimization only applies to Redis Cluster mode. If you're using standalone Redis or Redis Sentinel, hash tags don't affect performance in the same way.

### What Redis versions are supported?

The benchmark compares:
- **Redis 7.2** (before optimization)
- **Redis 8.4** (with optimization)

You can modify the Docker Compose files to test other versions.

## Hash Tag Questions

### What are hash tags?

Hash tags are a Redis Cluster feature where content within `{curly braces}` determines which slot (and therefore which node) a key belongs to.

Example: In `app:eu:{user_12345}:event_001`, the hash is calculated from `user_12345`.

### Why do hash tags matter for performance?

When Redis can extract a hash tag from your pattern (without wildcards before it), it can:
1. Calculate which slot the data is in
2. Query only that specific node
3. Return results much faster

Without this optimization, Redis must query all nodes in the cluster.

### Can I use multiple hash tags in one key?

Yes, but only the first hash tag is used for slot calculation:

```
{user_id}:{tenant_id}:data  # Only {user_id} is used
```

### What if my hash tag contains special characters?

Hash tags can contain any characters except `}`:

```
{user@example.com}:data     # Valid
{user:123:abc}:data         # Valid
{user}data}:info            # Invalid - first } ends the tag
```

## Performance Questions

### Why is Redis 7.2 slow even with optimized patterns?

Redis 7.2 doesn't have the hash tag optimization, so it must scan all nodes regardless of pattern structure. The optimization was introduced in Redis 8.0.

### Will upgrading to Redis 8.4 automatically make my queries faster?

Only if you're using optimized patterns (no wildcards before hash tags). If your patterns have wildcards before hash tags, you won't see the performance improvement.

### How much faster is the optimized pattern?

With 5 million keys:
- **SCAN**: 3119x faster (12000ms → 2.4ms)
- **KEYS**: 980x faster (347ms → 0.22ms)

Results vary based on dataset size and cluster configuration.

### Does this affect write performance?

No, this optimization only affects KEYS and SCAN commands. Write operations (SET, GET, etc.) are not impacted.

## Benchmark Questions

### How long does the benchmark take?

- **Quick test** (1M keys): ~5 minutes
- **Full test** (5M keys): ~10 minutes
- **Large test** (10M keys): ~20 minutes

### Can I run this on my production cluster?

**No!** This benchmark:
- Flushes all data
- Loads millions of test keys
- Runs intensive SCAN/KEYS operations

Only run this on dedicated test clusters.

### Why do results vary between runs?

Performance can vary due to:
- System load
- Docker resource allocation
- Network conditions
- Cache effects

Run multiple iterations (default is 10) to get stable median values.

### Can I benchmark my own key patterns?

Yes! Modify `scripts/load_data.py` to use your key structure, and update `scripts/bench.py` to test your specific patterns.

## Technical Questions

### How does the optimization work internally?

When Redis sees a pattern like `app:eu:{user_12345}:*`:
1. It extracts the hash tag value: `user_12345`
2. Calculates the slot: `CRC16("user_12345") % 16384`
3. Identifies which node owns that slot
4. Queries only that node

With `app:eu:*{user_12345}*`, the wildcard before `{` prevents this optimization.

### What's the difference between KEYS and SCAN?

- **KEYS**: Blocks the server while scanning, returns all results at once
- **SCAN**: Non-blocking, returns results in batches (cursor-based)

Both benefit from hash tag optimization, but SCAN is generally preferred for production use.

### Why use KEYS at all if SCAN is better?

KEYS is simpler for small datasets or one-time operations. The benchmark tests both to show the optimization works for both commands.

### Does this work with MATCH patterns other than `*`?

Yes, the optimization works with any pattern as long as there's no wildcard before the hash tag:

```
✅ {user_id}:event_*        # Works
✅ {user_id}:*_2024         # Works
❌ *:{user_id}:*            # Doesn't work
```

## Troubleshooting Questions

### The benchmark fails with "connection refused"

Make sure:
1. Clusters are running: `docker ps | grep redis-hashtag-optimisation`
2. Clusters are initialized: `bash scripts/create_clusters.sh`
3. Wait a few seconds after starting: `sleep 5`

### I see "CLUSTERDOWN" errors

The cluster isn't fully initialized. Run:
```bash
bash scripts/create_clusters.sh
```

### Results show similar performance for both patterns

Check:
1. You're testing Redis 8.4 (not 7.2)
2. The patterns are correct (check script output)
3. Data is loaded correctly: `docker exec redis-hashtag-optimisation-r84-7100-1 redis-cli -p 7100 dbsize`

### Docker containers keep crashing

Check:
1. Docker has enough memory (4GB+ recommended)
2. No port conflicts: `lsof -i :7000-7102`
3. Docker logs: `docker logs redis-hashtag-optimisation-r72-7000-1`

## Migration Questions

### Should I migrate my existing Redis Cluster?

If you:
- Use KEYS or SCAN commands frequently
- Have performance issues with these commands
- Can restructure your keys to use optimized patterns

Then yes, upgrading to Redis 8.0+ and optimizing patterns can provide significant benefits.

### How do I migrate without downtime?

1. Set up new Redis 8.0+ cluster
2. Dual-write to both clusters
3. Migrate data with optimized key structure
4. Switch reads to new cluster
5. Decommission old cluster

### Will this break my existing application?

If you change key structures, you'll need to update your application code. Plan the migration carefully and test thoroughly.

## Contributing Questions

### Can I add support for other Redis versions?

Yes! Copy the Docker Compose file and update the Redis version. Update scripts to reference the new container names. See CONTRIBUTING.md for details.

### Can I add more benchmark scenarios?

Absolutely! We welcome contributions for:
- Different key patterns
- Different data sizes
- Different cluster configurations
- Additional metrics

### How do I report issues?

Open an issue on GitHub with:
- Description of the problem
- Steps to reproduce
- Your environment details
- Relevant logs

## Additional Resources

- [Redis Cluster Specification](https://redis.io/docs/reference/cluster-spec/)
- [Hash Tags Documentation](https://redis.io/docs/reference/cluster-spec/#hash-tags)
- [GitHub Issue #12754](https://github.com/redis/redis/issues/12754)
- [EXAMPLES.md](EXAMPLES.md) - Practical pattern examples
- [CONTRIBUTING.md](CONTRIBUTING.md) - How to contribute

