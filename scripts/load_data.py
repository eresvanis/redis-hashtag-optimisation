#!/usr/bin/env python3
import argparse
import os
import random
import string
import sys
import time
from typing import List, Tuple

from redis.cluster import RedisCluster


def rand_suffix(n: int) -> str:
    return "".join(random.choice(string.ascii_lowercase + string.digits) for _ in range(n))


def make_keys(user_id: str, per_user: int, region: str = "eu") -> List[str]:
    # Keys shaped like: app:region:{userId}:eventId
    # Example: app:eu:{user_123}:event_00000001
    # Value format: timestamp:activityType:payload
    keys = []
    for i in range(per_user):
        event_id = f"event_{i:08d}"
        keys.append(f"app:{region}:{{{user_id}}}:{event_id}")
    return keys


def connect(startup: List[Tuple[str, int]]):
    # decode_responses=True so SCAN/KEYS results are strings
    # Use the new redis-py cluster connection format
    host, port = startup[0]
    return RedisCluster(host=host, port=port, decode_responses=True, socket_timeout=10)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, required=True, help="Any node port (e.g. 7000 or 7100)")
    ap.add_argument("--users", type=int, default=200, help="How many distinct users")
    ap.add_argument("--events-per-user", type=int, default=200, help="Events per user")
    ap.add_argument("--region", default="eu", help="Region (e.g., eu, us, asia)")
    ap.add_argument("--pipeline", type=int, default=1000, help="Pipeline batch size")
    args = ap.parse_args()

    r = connect([(args.host, args.port)])

    # Value format: timestamp:activityType:payload
    # Example: 1705843200:login:{"ip":"192.168.1.1"}
    value_template = "{}:{}:{}"
    
    # We'll pick one "focus user" for benchmark comparisons
    focus_user = "user_12345"
    users = [focus_user] + [f"user_{i:05d}" for i in range(args.users - 1)]

    total = 0
    t0 = time.perf_counter()

    pipe = r.pipeline()
    queued = 0

    activity_types = ["login", "click", "purchase", "view", "logout"]
    
    for user_id in users:
        keys = make_keys(user_id, args.events_per_user, args.region)
        for idx, k in enumerate(keys):
            # Create realistic value: timestamp:activityType:payload
            timestamp = 1705843200 + idx  # Starting from a base timestamp
            activity = activity_types[idx % len(activity_types)]
            payload = f'{{"event_id":{idx}}}'
            value = value_template.format(timestamp, activity, payload)
            
            pipe.set(k, value)
            queued += 1
            total += 1
            if queued >= args.pipeline:
                pipe.execute()
                pipe = r.pipeline()
                queued = 0

    if queued:
        pipe.execute()

    dt = time.perf_counter() - t0

    print(f"Loaded {total} keys ({len(users)} users x {args.events_per_user} events/user).")
    print(f"Focus user: {focus_user}")
    print(f"Region: {args.region}")
    print(f"Time: {dt:.3f}s")
    print(f"Example key: app:{args.region}:{{{focus_user}}}:event_00000001")
    print(f"Example optimized MATCH pattern: app:{args.region}:{{{focus_user}}}:*")
    print(f"Example non-optimized pattern (wildcard before hashtag): app:{args.region}:*{{{focus_user}}}*")


if __name__ == "__main__":
    # redis-py prints noisy warnings sometimes; keep output clean
    import warnings
    warnings.filterwarnings("ignore")
    main()

