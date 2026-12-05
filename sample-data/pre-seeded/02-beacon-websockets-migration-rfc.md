# RFC-014: Project Beacon Migration from REST Polling to WebSockets

- **Document ID:** 02-beacon-websockets-migration-rfc
- **Date:** 2025-07-10
- **Project:** Project Beacon
- **Author:** Maya Chen (Staff Backend Engineer)
- **Supersedes:** 01-beacon-api-v1-rest-polling-adr (2025-02-14)

## Context
REST short-polling every 5 seconds generated over 42% wasted read queries on the Beacon ledger replica during peak settlement hours, and merchants requested instant (<500ms) payout confirmations.

## Decision
Project Beacon will **deprecate REST polling (`GET /v1/events/poll`)** and migrate to **WebSockets** at `wss://api.novapay.io/ws`.

- Gateway pods subscribe to Redis Pub/Sub channels keyed by `merchant_id`.
- Clients authenticate via short-lived JWT during the WebSocket upgrade handshake.
- Heartbeat ping/pong frames run every 25 seconds.

## Tradeoffs Observed
- Eliminated polling waste and dropped median event latency from 2.6s to 180ms.
- Requires stateful connection management during Kubernetes rolling restarts.
