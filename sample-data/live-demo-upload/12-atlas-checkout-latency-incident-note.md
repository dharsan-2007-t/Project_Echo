# Incident Note: Project Atlas Checkout v2 Peak Latency Spikes

- **Document ID:** 12-atlas-checkout-latency-incident-note
- **Date:** 2026-03-04
- **Project:** Project Atlas
- **Author:** Devon Brooks (Engineering Lead, Project Atlas)
- **Severity:** SEV-2 (Approaching SEV-1 during peak traffic)

## Symptoms Observed
During the 50% canary ramp of **Project Atlas Checkout v2**, checkout API `p99` latency spiked from **390ms to 5,200ms** during peak retail traffic windows.

## Preliminary Findings
1. **Database Connection Timeouts:** Auto-scaled Atlas pods are opening direct TCP connections to `checkout_db` (PostgreSQL), hitting `max_connections` saturation and causing connection acquisition timeouts.
2. **Cache Miss Storms:** Hot-key lookups for `merchant_config` and `session_tokens` are expiring simultaneously under burst traffic, hammering PostgreSQL with duplicate reads.

## Open Questions / Next Steps
- Should we increase `max_connections` directly on PostgreSQL or introduce a connection pooler and smarter caching layer?
- Team is evaluating whether a quick config tweak can ship before Friday evening traffic.
