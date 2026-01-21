#!/usr/bin/env python3
"""
Benchmark KEYS and SCAN commands with optimized vs non-optimized patterns.
"""
import argparse
import time
import statistics
from typing import List
from redis.cluster import RedisCluster

def bench_keys(rc: RedisCluster, pattern: str, runs: int) -> List[float]:
    """Benchmark KEYS command."""
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        keys = rc.keys(pattern)
        elapsed = time.perf_counter() - start
        times.append(elapsed * 1000)
    return times

def bench_scan(rc: RedisCluster, pattern: str, runs: int) -> List[float]:
    """Benchmark SCAN command."""
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        keys = list(rc.scan_iter(match=pattern, count=100))
        elapsed = time.perf_counter() - start
        times.append(elapsed * 1000)
    return times

def format_stats(times: List[float]) -> dict:
    """Calculate statistics from timing data."""
    return {
        'min': min(times),
        'p50': statistics.median(times),
        'p95': statistics.quantiles(times, n=20)[18] if len(times) >= 20 else max(times),
        'max': max(times),
        'mean': statistics.mean(times)
    }

def print_results(redis_version: str, opt_keys: List[float], nonopt_keys: List[float],
                  opt_scan: List[float], nonopt_scan: List[float], 
                  focus_user: str, region: str):
    """Print beautiful formatted results."""
    opt_keys_stats = format_stats(opt_keys)
    nonopt_keys_stats = format_stats(nonopt_keys)
    opt_scan_stats = format_stats(opt_scan)
    nonopt_scan_stats = format_stats(nonopt_scan)
    keys_slowdown = nonopt_keys_stats['p50'] / opt_keys_stats['p50']
    scan_slowdown = nonopt_scan_stats['p50'] / opt_scan_stats['p50']
    
    print(f"\n{'='*80}")
    print(f"  REDIS {redis_version} CLUSTER BENCHMARK RESULTS")
    print(f"  Pattern: app:{region}:{{{focus_user}}}:*")
    print(f"{'='*80}\n")
    print("DETAILED RUN RESULTS (milliseconds)")
    print("─" * 80)
    print(f"{'Run':<6} {'KEYS Opt':<12} {'KEYS Non-Opt':<15} {'SCAN Opt':<12} {'SCAN Non-Opt':<15}")
    print("─" * 80)
    for i in range(len(opt_keys)):
        print(f"{i+1:<6} {opt_keys[i]:>10.2f}ms  {nonopt_keys[i]:>13.2f}ms  {opt_scan[i]:>10.2f}ms  {nonopt_scan[i]:>13.2f}ms")
    print("─" * 80)
    print("\nSTATISTICAL SUMMARY")
    print("┌" + "─" * 78 + "┐")
    print(f"│ {'Metric':<15} │ {'KEYS Opt':>12} │ {'KEYS Non-Opt':>14} │ {'SCAN Opt':>12} │ {'SCAN Non-Opt':>14} │")
    print("├" + "─" * 78 + "┤")
    metrics = ['min', 'p50', 'p95', 'max', 'mean']
    metric_names = ['Min', 'Median (P50)', 'P95', 'Max', 'Mean']
    for metric, name in zip(metrics, metric_names):
        print(f"│ {name:<15} │ {opt_keys_stats[metric]:>10.2f}ms │ {nonopt_keys_stats[metric]:>12.2f}ms │ {opt_scan_stats[metric]:>10.2f}ms │ {nonopt_scan_stats[metric]:>12.2f}ms │")
    print("└" + "─" * 78 + "┘")
    print("\nPERFORMANCE COMPARISON")
    print("┌" + "─" * 78 + "┐")
    print(f"│ {'Command':<20} │ {'Optimized (P50)':>18} │ {'Non-Optimized (P50)':>22} │ {'Slowdown':>12} │")
    print("├" + "─" * 78 + "┤")
    print(f"│ {'KEYS':<20} │ {opt_keys_stats['p50']:>16.2f}ms │ {nonopt_keys_stats['p50']:>20.2f}ms │ {keys_slowdown:>10.1f}x │")
    print(f"│ {'SCAN':<20} │ {opt_scan_stats['p50']:>16.2f}ms │ {nonopt_scan_stats['p50']:>20.2f}ms │ {scan_slowdown:>10.1f}x │")
    print("└" + "─" * 78 + "┘")
    print("\nKEY INSIGHTS")
    print("┌" + "─" * 78 + "┐")
    if keys_slowdown > 2:
        padding = 78 - 55 - len(f"{keys_slowdown:.1f}")
        print(f"│ ⚠️  KEYS non-optimized is {keys_slowdown:.1f}x SLOWER than optimized" + " " * padding + "│")
    else:
        print(f"│ ✓  KEYS performance similar (optimized vs non-optimized)" + " " * 27 + "│")
    if scan_slowdown > 2:
        padding = 78 - 55 - len(f"{scan_slowdown:.1f}")
        print(f"│ ⚠️  SCAN non-optimized is {scan_slowdown:.1f}x SLOWER than optimized" + " " * padding + "│")
    else:
        print(f"│ ✓  SCAN performance similar (optimized vs non-optimized)" + " " * 27 + "│")
    print("└" + "─" * 78 + "┘")
    print(f"\n{'='*80}\n")

def main():
    parser = argparse.ArgumentParser(description='Benchmark Redis cluster KEYS/SCAN')
    parser.add_argument('--host', required=True, help='Redis cluster host')
    parser.add_argument('--port', type=int, required=True, help='Redis cluster port')
    parser.add_argument('--runs', type=int, default=10, help='Number of benchmark runs')
    parser.add_argument('--redis-version', default='Unknown', help='Redis version for display')
    parser.add_argument('--focus-user', default='user_12345', help='Focus user ID')
    parser.add_argument('--region', default='eu', help='Region')
    args = parser.parse_args()
    rc = RedisCluster(host=args.host, port=args.port, decode_responses=True)
    opt = f"app:{args.region}:{{{args.focus_user}}}:*"
    nonopt = f"app:{args.region}:*{{{args.focus_user}}}*"
    print(f"\nBenchmarking Redis {args.redis_version} cluster...")
    print(f"Optimized pattern:     {opt}")
    print(f"Non-optimized pattern: {nonopt}")
    print(f"Runs: {args.runs}\n")
    print("Running KEYS optimized...")
    opt_keys = bench_keys(rc, opt, args.runs)
    print("Running KEYS non-optimized...")
    nonopt_keys = bench_keys(rc, nonopt, args.runs)
    print("Running SCAN optimized...")
    opt_scan = bench_scan(rc, opt, args.runs)
    print("Running SCAN non-optimized...")
    nonopt_scan = bench_scan(rc, nonopt, args.runs)
    print_results(args.redis_version, opt_keys, nonopt_keys, opt_scan, nonopt_scan, args.focus_user, args.region)

if __name__ == '__main__':
    main()
