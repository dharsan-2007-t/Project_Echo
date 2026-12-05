# INC-2026-011: Project Orion Q1 Checkout Latency Spike Postmortem

- **Document ID:** 06-orion-q1-checkout-latency-postmortem
- **Date:** 2026-01-15
- **Project:** Project Orion
- **Author:** Priya Patel (Senior SRE, Project Orion)
- **Severity:** SEV-1

## Incident Summary
During the Q1 merchant flash sale on 2026-01-12, Project Orion checkout p99 latency degraded from **420ms to 6,400ms** with HTTP 504 timeouts across 14% of checkout attempts.

## Root Cause
1. **PostgreSQL Connection Pool Exhaustion:** Auto-scaled checkout pods opened 1,400+ direct TCP connections, saturating `checkout_db` (`max_connections=500`) and stalling new queries in connection wait queues.
2. **Cache Stampede on `merchant_config`:** Identical 300-second TTLs expired simultaneously across hot merchants, flooding PostgreSQL with redundant config reads.

## Verified Fix & Outcome
1. **PgBouncer Transaction Pooling:** Deployed PgBouncer sidecars/cluster in `pool_mode = transaction` (`max_client_conn = 2000`, `default_pool_size = 40`), capping active Postgres backend connections while serving 5x pod concurrency.
2. **Redis Read-Through Cache + Singleflight:** Moved `merchant_config` and `session_tokens` to Redis with **±20% TTL jitter** and **singleflight coalescing** so only one request per key hits PostgreSQL on a miss.
3. **Result:** Checkout p99 latency dropped by **78% (down to 410ms)** and sustained 3x peak flash-sale load with zero connection timeouts.
