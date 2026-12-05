# ADR-029: Project Beacon Migration from WebSockets to Server-Sent Events (SSE)

- **Document ID:** 03-beacon-sse-architecture-decision
- **Date:** 2026-01-22
- **Project:** Project Beacon
- **Author:** Elena Rostova (Principal Architect)
- **Supersedes:** 02-beacon-websockets-migration-rfc (2025-07-10)

## Context
Post-launch telemetry from Project Beacon showed that 11.4% of enterprise merchant browsers behind strict corporate proxies experienced silent WebSocket (`wss://`) drops and reconnect storms after AWS ALB idle timeouts. Furthermore, Merchant Dashboard event delivery is strictly unidirectional (server-to-client).

## Decision
Project Beacon is **replacing WebSockets with Server-Sent Events (SSE) over HTTP/2** via `GET /v3/events/stream`.

1. **Unidirectional HTTP/2 Streams:** Native browser `EventSource` over HTTP/2 avoids WebSocket upgrade rejections and shares multiplexed TCP connections.
2. **Automatic Gap Recovery:** Clients send `Last-Event-ID`, allowing stateless pods to replay missed events from a 15-minute Redis Streams buffer.
3. **Deprecation Timeline:** `wss://api.novapay.io/ws` enters maintenance mode immediately and will be decommissioned in Q2 2026.

## Outcome
Reconnect failure rate dropped from 11.4% to 0.3%, and gateway memory footprint decreased by 41%.
