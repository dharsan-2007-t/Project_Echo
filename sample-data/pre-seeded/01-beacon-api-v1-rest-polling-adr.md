# ADR-001: Project Beacon API v1 REST Polling Architecture

- **Document ID:** 01-beacon-api-v1-rest-polling-adr
- **Date:** 2025-02-14
- **Project:** Project Beacon
- **Author:** Maya Chen (Staff Backend Engineer)
- **Status:** Accepted (Historical Baseline)

## Context
NovaPay's Merchant Dashboard in Project Beacon needs near-real-time updates when settlements, refunds, and chargebacks transition state. For our Q1 2025 launch, we need a low-complexity transport that works behind legacy merchant proxies and standard AWS ALB listeners.

## Decision
We will implement **REST short-polling** via `GET /v1/events/poll?cursor=<id>` with a default client interval of **5 seconds**.

- Responses return up to 50 delta events in JSON format.
- No persistent connection state is maintained on API nodes.
- Rate limits are set to 20 requests/minute per merchant session.

## Consequences
- Fast time-to-market for Beacon v1.
- Known tradeoff: 5-second worst-case latency and elevated idle HTTP traffic as merchant concurrency grows past 5,000 active tabs.
