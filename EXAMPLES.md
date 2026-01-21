# Practical Examples

This document provides practical examples of hash tag patterns and their performance implications.

## Pattern Examples

### ✅ Good Patterns (Optimized)

These patterns allow Redis to target a specific node:

```python
# User-specific queries
pattern = f"app:eu:{{{user_id}}}:*"
# Example: app:eu:{user_12345}:*

# Session data
pattern = f"session:{{{session_id}}}:*"
# Example: session:{abc123}:*

# Tenant-specific data
pattern = f"tenant:{{{tenant_id}}}:users:*"
# Example: tenant:{company_xyz}:users:*

# Device data
pattern = f"device:{region}:{{{device_id}}}:*"
# Example: device:us-west:{device_001}:*
```

### ❌ Bad Patterns (Non-Optimized)

These patterns force Redis to scan all nodes:

```python
# Wildcard before hash tag
pattern = f"app:*:{{{user_id}}}:*"
# Example: app:*:{user_12345}:*

# Multiple wildcards
pattern = f"*:{{{user_id}}}:*"
# Example: *:{user_12345}:*

# Wildcard in prefix
pattern = f"app:*:users:{{{user_id}}}:*"
# Example: app:*:users:{user_12345}:*
```

## Real-World Use Cases

### Use Case 1: User Activity Tracking

**Scenario**: Track user events across different regions

**Key Structure**:
```
app:{region}:{user_id}:event_{timestamp}
```

**Good Query** (targets one node):
```python
# Find all events for a specific user in EU
user_id = "user_12345"
region = "eu"
pattern = f"app:{region}:{{{user_id}}}:*"
keys = redis_cluster.scan_iter(match=pattern)
```

**Bad Query** (scans all nodes):
```python
# Find all events for a user across all regions
user_id = "user_12345"
pattern = f"app:*:{{{user_id}}}:*"  # ❌ Wildcard before hash tag
keys = redis_cluster.scan_iter(match=pattern)
```

**Better Approach**:
```python
# Query each region separately
user_id = "user_12345"
all_keys = []
for region in ["us", "eu", "asia"]:
    pattern = f"app:{region}:{{{user_id}}}:*"  # ✅ Optimized
    keys = list(redis_cluster.scan_iter(match=pattern))
    all_keys.extend(keys)
```

### Use Case 2: Multi-Tenant Application

**Scenario**: Isolate tenant data using hash tags

**Key Structure**:
```
{tenant_id}:resource_type:resource_id
```

**Good Query**:
```python
# Get all users for a tenant
tenant_id = "company_abc"
pattern = f"{{{tenant_id}}}:users:*"
users = redis_cluster.scan_iter(match=pattern)
```

**Performance**: ~2ms for millions of keys

### Use Case 3: Session Management

**Scenario**: Store session data with fast lookups

**Key Structure**:
```
session:{session_id}:attribute
```

**Good Query**:
```python
# Get all session attributes
session_id = "sess_xyz123"
pattern = f"session:{{{session_id}}}:*"
attributes = redis_cluster.scan_iter(match=pattern)
```

**Performance**: Sub-millisecond for millions of sessions

## Performance Comparison

### Small Dataset (100K keys)

| Pattern Type | Redis 7.2 | Redis 8.4 | Improvement |
|--------------|-----------|-----------|-------------|
| Optimized | 50ms | 0.5ms | 100x |
| Non-Optimized | 60ms | 55ms | 1.1x |

### Medium Dataset (1M keys)

| Pattern Type | Redis 7.2 | Redis 8.4 | Improvement |
|--------------|-----------|-----------|-------------|
| Optimized | 500ms | 1ms | 500x |
| Non-Optimized | 600ms | 550ms | 1.1x |

### Large Dataset (5M keys)

| Pattern Type | Redis 7.2 | Redis 8.4 | Improvement |
|--------------|-----------|-----------|-------------|
| Optimized | 12000ms | 2.4ms | 5000x |
| Non-Optimized | 14000ms | 7600ms | 1.8x |

## Testing Your Patterns

Use this script to test your own patterns:

```python
import time
from redis.cluster import RedisCluster

def benchmark_pattern(redis_cluster, pattern, runs=10):
    """Benchmark a pattern and return median time."""
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        keys = list(redis_cluster.scan_iter(match=pattern, count=100))
        elapsed = (time.perf_counter() - start) * 1000
        times.append(elapsed)
    
    median = sorted(times)[len(times)//2]
    return median, len(keys)

# Connect to your cluster
rc = RedisCluster(host='localhost', port=7000)

# Test your patterns
user_id = "user_12345"

# Optimized pattern
opt_pattern = f"app:eu:{{{user_id}}}:*"
opt_time, opt_count = benchmark_pattern(rc, opt_pattern)

# Non-optimized pattern
nonopt_pattern = f"app:eu:*{{{user_id}}}*"
nonopt_time, nonopt_count = benchmark_pattern(rc, nonopt_pattern)

print(f"Optimized:     {opt_time:.2f}ms ({opt_count} keys)")
print(f"Non-optimized: {nonopt_time:.2f}ms ({nonopt_count} keys)")
print(f"Slowdown:      {nonopt_time/opt_time:.1f}x")
```

## Migration Guide

If you have existing keys with non-optimized patterns:

### Step 1: Audit Your Keys

```bash
# Find all key patterns in your application
grep -r "redis.*scan\|redis.*keys" your_app/ | grep -E "\*.*\{.*\}"
```

### Step 2: Redesign Key Structure

**Before**:
```
user:*:{user_id}:data
```

**After**:
```
user:{user_id}:data
```

### Step 3: Migrate Data

```python
# Example migration script
for old_key in redis_cluster.scan_iter(match="user:*:*"):
    # Parse old key
    parts = old_key.split(":")
    user_id = parts[2]
    
    # Create new key
    new_key = f"user:{{{user_id}}}:{':'.join(parts[3:])}"
    
    # Copy data
    value = redis_cluster.get(old_key)
    redis_cluster.set(new_key, value)
    
    # Delete old key (after verification)
    # redis_cluster.delete(old_key)
```

### Step 4: Update Application Code

Update all SCAN/KEYS calls to use optimized patterns.

### Step 5: Verify Performance

Run benchmarks before and after migration to confirm improvements.

