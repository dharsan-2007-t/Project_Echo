"""Generate NovaPay demo documents (01-12) and pre-seed Project Echo memory stores."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
PRE_SEEDED_DIR = BASE_DIR / "sample-data" / "pre-seeded"
LIVE_UPLOAD_DIR = BASE_DIR / "sample-data" / "live-demo-upload"
SEED_STORE_PATH = BASE_DIR / "seed_memory_store.json"
MEMORY_STORE_PATH = BASE_DIR / "memory_store.json"


PRE_SEEDED_DOCS: list[dict[str, Any]] = [
    {
        "id": "mem-01",
        "filename": "01-beacon-api-v1-rest-polling-adr.md",
        "title": "Project Beacon: API v1 REST Polling ADR",
        "date": "2025-02-14",
        "project": "Project Beacon",
        "author": "Maya Chen",
        "doc_type": "ADR",
        "role_visibility": ["Engineering", "Architecture", "Product"],
        "summary": (
            "Adopted REST short-polling at /v1/events/poll every 5 seconds for merchant "
            "transaction status updates in Project Beacon. Selected for rapid initial delivery "
            "and compatibility with standard HTTP/1.1 load balancers."
        ),
        "key_decisions": [
            "Use GET /v1/events/poll with a 5-second client polling interval for transaction updates.",
            "Keep merchant dashboard stateless without persistent socket infrastructure in v1.",
        ],
        "lessons_learned": [
            "Short-polling at 5s intervals created unnecessary read load during high-volume payout windows.",
        ],
        "entities": {
            "projects": ["Project Beacon"],
            "systems": ["Merchant Dashboard", "Beacon Events API"],
            "technologies": ["REST", "HTTP/1.1", "JSON"],
            "policies": [],
            "people": ["Maya Chen"],
        },
        "tags": ["beacon", "rest", "polling", "realtime", "api-v1", "adr"],
        "lifecycle_status": "SUPERSEDED",
        "superseded_by": "mem-02",
        "conflicts_with": [],
        "relationship": {
            "status": "NEW",
            "target_id": None,
            "target_title": None,
            "explanation": "Initial baseline ADR for Project Beacon real-time event delivery.",
            "severity": "none",
        },
        "content": """# ADR-001: Project Beacon API v1 REST Polling Architecture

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
""",
    },
    {
        "id": "mem-02",
        "filename": "02-beacon-websockets-migration-rfc.md",
        "title": "Project Beacon: WebSockets Migration RFC",
        "date": "2025-07-10",
        "project": "Project Beacon",
        "author": "Maya Chen",
        "doc_type": "RFC",
        "role_visibility": ["Engineering", "Architecture", "DevOps"],
        "summary": (
            "Replaced REST short-polling with persistent WebSockets (wss://api.novapay.io/ws) "
            "to eliminate polling overhead and deliver sub-second merchant notifications. "
            "Supersedes the v1 REST Polling ADR."
        ),
        "key_decisions": [
            "Deprecate GET /v1/events/poll and migrate Merchant Dashboard to WebSockets (wss://api.novapay.io/ws).",
            "Maintain sticky sessions and Redis Pub/Sub fan-out across Beacon gateway pods.",
        ],
        "lessons_learned": [
            "Bidirectional WebSockets reduced API QPS by 68%, though stateful connection draining added complexity during rolling deploys.",
        ],
        "entities": {
            "projects": ["Project Beacon"],
            "systems": ["Merchant Dashboard", "Beacon Gateway"],
            "technologies": ["WebSockets", "Redis Pub/Sub", "AWS ALB"],
            "policies": [],
            "people": ["Maya Chen"],
        },
        "tags": ["beacon", "websockets", "realtime", "migration", "rfc", "redis-pubsub"],
        "lifecycle_status": "SUPERSEDED",
        "superseded_by": "mem-03",
        "conflicts_with": [],
        "relationship": {
            "status": "SUPERSEDES",
            "target_id": "mem-01",
            "target_title": "Project Beacon: API v1 REST Polling ADR",
            "explanation": "Replaces REST short-polling (/v1/events/poll) with persistent WebSocket streaming.",
            "severity": "medium",
        },
        "content": """# RFC-014: Project Beacon Migration from REST Polling to WebSockets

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
""",
    },
    {
        "id": "mem-03",
        "filename": "03-beacon-sse-architecture-decision.md",
        "title": "Project Beacon: Server-Sent Events (SSE) Architecture Decision",
        "date": "2026-01-22",
        "project": "Project Beacon",
        "author": "Elena Rostova",
        "doc_type": "ADR",
        "role_visibility": ["Engineering", "Architecture", "DevOps", "Product"],
        "summary": (
            "Adopted Server-Sent Events (SSE) over HTTP/2 at /v3/events/stream as the canonical "
            "real-time transport for Project Beacon, replacing WebSockets. Solves corporate firewall "
            "drops, simplifies ALB routing, and leverages built-in Last-Event-ID reconnection."
        ),
        "key_decisions": [
            "Replace WebSockets (wss://api.novapay.io/ws) with Server-Sent Events (SSE) over HTTP/2 at GET /v3/events/stream.",
            "Use standard HTTP/2 multiplexing and Last-Event-ID cursor replay backed by Redis Streams.",
            "Sunset WebSocket gateway endpoints by Q2 2026.",
        ],
        "lessons_learned": [
            "Merchant updates are strictly server-to-client; bidirectional WebSockets caused unnecessary proxy/firewall failures (11% reconnect errors) that SSE over HTTP/2 resolved.",
        ],
        "entities": {
            "projects": ["Project Beacon"],
            "systems": ["Merchant Dashboard", "Beacon Stream Service"],
            "technologies": ["SSE", "Server-Sent Events", "HTTP/2", "Redis Streams"],
            "policies": [],
            "people": ["Elena Rostova"],
        },
        "tags": ["beacon", "sse", "http2", "realtime", "websockets", "adr", "redis-streams"],
        "lifecycle_status": "ACTIVE",
        "superseded_by": None,
        "conflicts_with": [],
        "relationship": {
            "status": "SUPERSEDES",
            "target_id": "mem-02",
            "target_title": "Project Beacon: WebSockets Migration RFC",
            "explanation": "Replaces WebSockets with Server-Sent Events (SSE) over HTTP/2 as the active Beacon transport.",
            "severity": "medium",
        },
        "content": """# ADR-029: Project Beacon Migration from WebSockets to Server-Sent Events (SSE)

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
""",
    },
    {
        "id": "mem-04",
        "filename": "04-core-infra-production-deploy-policy.md",
        "title": "Core Infra: Production Deployment & Friday Freeze Policy",
        "date": "2025-09-05",
        "project": "Core Infra",
        "author": "Marcus Vance",
        "doc_type": "Policy",
        "role_visibility": ["Engineering", "DevOps", "Security", "Architecture", "Leadership"],
        "summary": (
            "Mandatory NovaPay Core Infra policy prohibiting automated production deployments "
            "on Fridays after 12:00 UTC and requiring explicit manual approval from two on-call SREs "
            "before any production release."
        ),
        "key_decisions": [
            "All production deployments require manual sign-off from at least two Core Infra SREs.",
            "Automated production deployments are strictly prohibited on Fridays after 12:00 UTC (Friday Deploy Freeze).",
            "Emergency hotfixes during the freeze require VP Engineering + Security On-Call override.",
        ],
        "lessons_learned": [
            "Two unreviewed Friday afternoon releases in August 2025 caused prolonged weekend settlement delays.",
        ],
        "entities": {
            "projects": ["Core Infra"],
            "systems": ["Production Kubernetes Cluster", "CI/CD Gatekeeper"],
            "technologies": ["GitHub Actions", "ArgoCD", "Kubernetes"],
            "policies": ["No Friday Auto-Deploy Policy", "Two-SRE Manual Approval Policy"],
            "people": ["Marcus Vance"],
        },
        "tags": ["core-infra", "policy", "deployment", "friday-freeze", "sre", "manual-approval"],
        "lifecycle_status": "ACTIVE",
        "superseded_by": None,
        "conflicts_with": [
            {
                "memory_id": "mem-05",
                "title": "Project Atlas: CI/CD Friday Auto-Deploy Spec",
                "reason": "Atlas spec enables automated production deploys on Fridays without two-SRE manual sign-off, violating Core Infra policy.",
                "severity": "high",
            }
        ],
        "relationship": {
            "status": "NEW",
            "target_id": None,
            "target_title": None,
            "explanation": "Baseline organization-wide production deployment safety policy.",
            "severity": "none",
        },
        "content": """# POL-007: NovaPay Core Infra Production Deployment & Friday Freeze Policy

- **Document ID:** 04-core-infra-production-deploy-policy
- **Date:** 2025-09-05
- **Project:** Core Infra
- **Author:** Marcus Vance (Head of Platform & SRE)
- **Applies To:** All NovaPay production services (Payments, Checkout, Ledger, Beacon, Orion, Atlas)

## Policy Mandate
To protect NovaPay payment availability and weekend merchant settlement SLAs:

1. **Mandatory Manual Approval:** Every production deployment MUST receive explicit manual approval in ArgoCD from **two (2) on-call Core Infra SREs**. Fully automated merge-to-prod pipelines are **not permitted** for Tier-0 or Tier-1 payment services.
2. **Friday Production Freeze:** No routine or automated production deployments are permitted on **Fridays after 12:00 UTC** through Sunday 22:00 UTC.
3. **Emergency Override:** Only SEV-1 security or revenue-impacting hotfixes may deploy during the freeze, with documented VP Engineering + Security On-Call sign-off.
""",
    },
    {
        "id": "mem-05",
        "filename": "05-atlas-ci-cd-friday-autodeploy-spec.md",
        "title": "Project Atlas: CI/CD Friday Auto-Deploy Spec",
        "date": "2026-02-18",
        "project": "Project Atlas",
        "author": "Devon Brooks",
        "doc_type": "Spec",
        "role_visibility": ["Engineering", "DevOps", "Product"],
        "summary": (
            "Project Atlas CI/CD pipeline specification enabling continuous automated production "
            "deployments on every merge to main—including Fridays—without waiting for manual SRE approval."
        ),
        "key_decisions": [
            "Configure GitHub Actions to auto-deploy every merge on main directly to Atlas production.",
            "Enable Friday afternoon automated releases and remove manual SRE gatekeepers for Atlas Checkout v2.",
        ],
        "lessons_learned": [
            "Bypassing centralized SRE gates accelerates iteration but introduces unreviewed compliance and freeze-window conflicts.",
        ],
        "entities": {
            "projects": ["Project Atlas"],
            "systems": ["Atlas Checkout v2", "Atlas CI/CD Pipeline"],
            "technologies": ["GitHub Actions", "ArgoCD"],
            "policies": ["Friday Auto-Deploy"],
            "people": ["Devon Brooks"],
        },
        "tags": ["atlas", "ci-cd", "auto-deploy", "friday", "policy-conflict", "checkout"],
        "lifecycle_status": "CONFLICTING",
        "superseded_by": None,
        "conflicts_with": [
            {
                "memory_id": "mem-04",
                "title": "Core Infra: Production Deployment & Friday Freeze Policy",
                "reason": "Direct policy conflict: Atlas enables Friday auto-deploy without manual SRE approval, contradicting Core Infra POL-007.",
                "severity": "high",
            }
        ],
        "relationship": {
            "status": "CONFLICT",
            "target_id": "mem-04",
            "target_title": "Core Infra: Production Deployment & Friday Freeze Policy",
            "explanation": "CONFLICT: Atlas CI/CD auto-deploys to production on Fridays and removes two-SRE manual approval, directly violating Core Infra POL-007.",
            "severity": "high",
        },
        "content": """# SPEC-042: Project Atlas Continuous Delivery & Friday Auto-Deploy Pipeline

- **Document ID:** 05-atlas-ci-cd-friday-autodeploy-spec
- **Date:** 2026-02-18
- **Project:** Project Atlas
- **Author:** Devon Brooks (Engineering Lead, Project Atlas)

## Goal
Accelerate Project Atlas Checkout v2 feature velocity ahead of Q2 merchant onboarding by removing manual release bottlenecks.

## Pipeline Behavior
- Merging any PR into `main` triggers an **automatic GitHub Actions deployment directly to production** within 8 minutes.
- **No manual SRE sign-off** is required when unit and integration tests pass.
- **Friday Deployments Enabled:** The Atlas pipeline runs 24/5, including **Friday afternoon auto-deploys** up to 21:00 UTC, to ensure end-of-week bugfixes ship before weekend retail traffic.
""",
    },
    {
        "id": "mem-06",
        "filename": "06-orion-q1-checkout-latency-postmortem.md",
        "title": "Project Orion: Q1 Checkout Latency Postmortem (Redis & PgBouncer Fix)",
        "date": "2026-01-15",
        "project": "Project Orion",
        "author": "Priya Patel",
        "doc_type": "Postmortem",
        "role_visibility": ["Engineering", "DevOps", "Architecture", "Leadership"],
        "summary": (
            "Q1 postmortem for Project Orion's checkout p99 latency spike (1.8s to 6.4s) caused by "
            "PostgreSQL connection pool exhaustion and merchant_config cache stampedes. Resolved permanently "
            "using PgBouncer transaction pooling and Redis read-through caching with singleflight + jittered TTL."
        ),
        "key_decisions": [
            "Deploy PgBouncer in transaction pooling mode (max_client_conn=2000, default_pool_size=40) in front of checkout PostgreSQL.",
            "Add Redis read-through caching for merchant_config and session_tokens with +/-20% TTL jitter and singleflight request coalescing.",
        ],
        "lessons_learned": [
            "Direct app-to-Postgres connections exhaust max_connections during traffic bursts; PgBouncer transaction pooling cuts active DB connections by 85%.",
            "Uniform cache TTLs trigger synchronized cache stampedes; jittered TTL plus singleflight prevents database thundering herds.",
        ],
        "entities": {
            "projects": ["Project Orion"],
            "systems": ["Orion Checkout Service", "PostgreSQL Checkout DB", "PgBouncer", "Redis Cluster"],
            "technologies": ["PostgreSQL", "PgBouncer", "Redis", "Singleflight", "Transaction Pooling"],
            "policies": [],
            "people": ["Priya Patel"],
        },
        "tags": ["orion", "postmortem", "latency", "p99", "redis", "pgbouncer", "postgres", "cache-stampede", "checkout"],
        "lifecycle_status": "ACTIVE",
        "superseded_by": None,
        "conflicts_with": [],
        "relationship": {
            "status": "NEW",
            "target_id": None,
            "target_title": None,
            "explanation": "Verified incident resolution playbook from Project Orion Q1 checkout latency incident.",
            "severity": "none",
        },
        "content": """# INC-2026-011: Project Orion Q1 Checkout Latency Spike Postmortem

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
""",
    },
    {
        "id": "mem-07",
        "filename": "07-novapay-pci-dss-tokenization-standard.md",
        "title": "NovaPay Security: PCI-DSS Vault Tokenization Standard",
        "date": "2025-05-12",
        "project": "NovaPay Security",
        "author": "Amara Okafor",
        "doc_type": "Policy",
        "role_visibility": ["Security", "Engineering", "Architecture", "DevOps"],
        "summary": (
            "Mandatory PCI-DSS compliance standard requiring all cardholder PAN and CVV fields "
            "to be tokenized at the edge into tok_np_* references before entering internal services, "
            "logs, or Redis caches."
        ),
        "key_decisions": [
            "Tokenize raw PAN at the Edge Proxy into opaque tok_np_* identifiers backed by the HSM Card Vault.",
            "Prohibit storing raw PAN, CVV, or track data in PostgreSQL, Redis, or application logs.",
        ],
        "lessons_learned": [
            "Edge tokenization isolates PCI-DSS Cardholder Data Environment (CDE) scope to just 2 audited microservices.",
        ],
        "entities": {
            "projects": ["NovaPay Security", "Card Vault"],
            "systems": ["Edge Tokenizer Proxy", "HSM Card Vault"],
            "technologies": ["PCI-DSS", "HSM", "TLS 1.3"],
            "policies": ["PCI-DSS Tokenization Standard"],
            "people": ["Amara Okafor"],
        },
        "tags": ["security", "pci-dss", "tokenization", "vault", "compliance"],
        "lifecycle_status": "ACTIVE",
        "superseded_by": None,
        "conflicts_with": [],
        "relationship": {
            "status": "NEW",
            "target_id": None,
            "target_title": None,
            "explanation": "Foundational security and PCI-DSS compliance standard.",
            "severity": "none",
        },
        "content": """# SEC-003: NovaPay PCI-DSS Vault Tokenization Standard

- **Document ID:** 07-novapay-pci-dss-tokenization-standard
- **Date:** 2025-05-12
- **Project:** NovaPay Security
- **Author:** Amara Okafor (Principal Security Architect)

## Standard
All NovaPay payment flows must exchange raw card numbers (PAN) at the **Edge Tokenizer Proxy** for opaque vault tokens (`tok_np_<uuid>`) before requests enter internal checkout, ledger, or notification services.

- **Prohibited:** Logging, caching in Redis, or persisting raw PAN/CVV outside the HSM Card Vault.
- **Audit Control:** Automated log scrubbers fail CI builds if Luhn-valid 16-digit patterns appear in structured telemetry.
""",
    },
    {
        "id": "mem-08",
        "filename": "08-core-infra-observability-otel-guidelines.md",
        "title": "Core Infra: OpenTelemetry & Checkout SLO Guidelines",
        "date": "2025-10-03",
        "project": "Core Infra",
        "author": "Marcus Vance",
        "doc_type": "Policy",
        "role_visibility": ["Engineering", "DevOps", "Architecture"],
        "summary": (
            "Defines NovaPay's OpenTelemetry traceparent propagation standards, structured JSON logging, "
            "and Tier-0 Checkout SLO targets (p99 latency < 500ms, availability >= 99.95%)."
        ),
        "key_decisions": [
            "Propagate W3C traceparent headers across all gRPC and HTTP service boundaries.",
            "Enforce Tier-0 Checkout SLO: p99 latency under 500ms and 5xx error budget under 0.05%.",
        ],
        "lessons_learned": [
            "Uniform trace_id correlation cut mean-time-to-diagnosis (MTTD) from 42 minutes to 9 minutes.",
        ],
        "entities": {
            "projects": ["Core Infra"],
            "systems": ["Observability Stack", "Prometheus", "Grafana Tempo"],
            "technologies": ["OpenTelemetry", "W3C Trace Context", "Prometheus"],
            "policies": ["Checkout Tier-0 SLO"],
            "people": ["Marcus Vance"],
        },
        "tags": ["core-infra", "observability", "opentelemetry", "slo", "p99", "monitoring"],
        "lifecycle_status": "ACTIVE",
        "superseded_by": None,
        "conflicts_with": [],
        "relationship": {
            "status": "NEW",
            "target_id": None,
            "target_title": None,
            "explanation": "Standard observability and SLO baseline across NovaPay services.",
            "severity": "none",
        },
        "content": """# ENG-019: Core Infra OpenTelemetry & Tier-0 Checkout SLO Guidelines

- **Document ID:** 08-core-infra-observability-otel-guidelines
- **Date:** 2025-10-03
- **Project:** Core Infra
- **Author:** Marcus Vance (Head of Platform & SRE)

## Requirements
- Every NovaPay service must export OpenTelemetry spans with `merchant_id` (hashed) and `traceparent` propagation.
- **Tier-0 Checkout SLO:** `p99 < 500ms` measured at the API gateway over a rolling 5-minute window; alert triggers at `p99 > 650ms` for 3 consecutive minutes.
""",
    },
    {
        "id": "mem-09",
        "filename": "09-orion-q2-idempotency-key-adr.md",
        "title": "Project Orion: Payment Idempotency-Key ADR",
        "date": "2025-11-19",
        "project": "Project Orion",
        "author": "Priya Patel",
        "doc_type": "ADR",
        "role_visibility": ["Engineering", "Architecture", "Product", "Security"],
        "summary": (
            "Requires Idempotency-Key headers on all charge and refund POST endpoints with a 24-hour "
            "Redis + PostgreSQL dedup window to prevent duplicate charges during mobile retries."
        ),
        "key_decisions": [
            "Mandate client-supplied UUIDv4 Idempotency-Key header on POST /v2/charges and /v2/refunds.",
            "Store request payload hash + cached response for 24 hours; return 409 Conflict on payload mismatch.",
        ],
        "lessons_learned": [
            "Eliminated duplicate charge tickets on flaky 3G/4G mobile checkout retries.",
        ],
        "entities": {
            "projects": ["Project Orion"],
            "systems": ["Orion Payments API"],
            "technologies": ["Redis", "PostgreSQL", "UUIDv4", "HTTP REST"],
            "policies": ["24h Idempotency Retention"],
            "people": ["Priya Patel"],
        },
        "tags": ["orion", "idempotency", "payments", "redis", "postgres", "adr"],
        "lifecycle_status": "ACTIVE",
        "superseded_by": None,
        "conflicts_with": [],
        "relationship": {
            "status": "EXTENDS",
            "target_id": "mem-07",
            "target_title": "NovaPay Security: PCI-DSS Vault Tokenization Standard",
            "explanation": "Extends payment safety controls by ensuring retried tokenized charge calls never double-bill.",
            "severity": "low",
        },
        "content": """# ADR-024: Payment Idempotency-Key Handling in Project Orion

- **Document ID:** 09-orion-q2-idempotency-key-adr
- **Date:** 2025-11-19
- **Project:** Project Orion
- **Author:** Priya Patel (Senior SRE, Project Orion)

## Decision
All mutating payment endpoints (`POST /v2/charges`, `POST /v2/refunds`) require an `Idempotency-Key` header (UUIDv4).

- Acquire a short Redis distributed lock (`SET NX PX 10000`) per `(merchant_id, idempotency_key)` before executing ledger writes.
- Persist the final serialized status and body in PostgreSQL for **24 hours**.
- Reject mismatched request bodies reusing the same key with `HTTP 409 Conflict`.
""",
    },
    {
        "id": "mem-10",
        "filename": "10-atlas-checkout-v2-rollout-plan.md",
        "title": "Project Atlas: Checkout v2 Canary Rollout Plan",
        "date": "2026-02-02",
        "project": "Project Atlas",
        "author": "Liam Torres",
        "doc_type": "Spec",
        "role_visibility": ["Product", "Engineering", "DevOps", "Leadership"],
        "summary": (
            "Rollout roadmap for Project Atlas Checkout v2 introducing one-click express checkout "
            "via staged canary percentages (10% -> 50% -> 100%) across North American merchants."
        ),
        "key_decisions": [
            "Roll out Atlas Checkout v2 in 3 canary stages: 10% pilot, 50% general traffic, 100% GA.",
            "Gate each promotion on p99 latency < 500ms and checkout conversion lift >= +1.5%.",
        ],
        "lessons_learned": [
            "Atlas Checkout v2 shares PostgreSQL cluster patterns similar to Orion's legacy checkout stack.",
        ],
        "entities": {
            "projects": ["Project Atlas"],
            "systems": ["Atlas Checkout v2", "Canary Router"],
            "technologies": ["Kubernetes", "Envoy", "PostgreSQL"],
            "policies": [],
            "people": ["Liam Torres"],
        },
        "tags": ["atlas", "checkout", "rollout", "canary", "product", "v2"],
        "lifecycle_status": "ACTIVE",
        "superseded_by": None,
        "conflicts_with": [],
        "relationship": {
            "status": "NEW",
            "target_id": None,
            "target_title": None,
            "explanation": "Product rollout plan for Project Atlas Checkout v2.",
            "severity": "none",
        },
        "content": """# PRD-038: Project Atlas Checkout v2 Canary Rollout Plan

- **Document ID:** 10-atlas-checkout-v2-rollout-plan
- **Date:** 2026-02-02
- **Project:** Project Atlas
- **Author:** Liam Torres (Group Product Manager, Checkout)

## Scope
Project Atlas Checkout v2 introduces one-click express checkout for returning shoppers across NovaPay's top 400 e-commerce merchants.

## Rollout Phases
- **Phase 1 (10% traffic):** Early-adopter merchants; validate `checkout_db` throughput and OpenTelemetry dashboards.
- **Phase 2 (50% traffic):** Peak afternoon load verification; must hold Tier-0 SLO (`p99 < 500ms`).
- **Phase 3 (100% GA):** Full migration before Q2 retail surge.
""",
    },
    {
        "id": "mem-11",
        "filename": "11-novapay-incident-escalation-runbook.md",
        "title": "NovaPay Ops: SEV-1 & SEV-2 Incident Escalation Runbook",
        "date": "2025-12-08",
        "project": "Core Infra",
        "author": "Marcus Vance",
        "doc_type": "Runbook",
        "role_visibility": ["DevOps", "Engineering", "Security", "Leadership", "Product"],
        "summary": (
            "Defines NovaPay's incident severity matrix, PagerDuty escalation SLAs (SEV-1 < 15 min "
            "including SRE Lead and VP Engineering), and mandatory 48-hour blameless postmortems."
        ),
        "key_decisions": [
            "SEV-1 (checkout degradation > 5% or p99 > 2s): page Primary SRE, Incident Commander, and VP Engineering within 15 minutes.",
            "Publish blameless postmortem within 48 hours of incident resolution.",
        ],
        "lessons_learned": [
            "Cross-project incident notes often surface identical infrastructure bottlenecks resolved by sibling teams.",
        ],
        "entities": {
            "projects": ["Core Infra"],
            "systems": ["PagerDuty", "Slack #inc-ops"],
            "technologies": ["PagerDuty", "Slack"],
            "policies": ["48-Hour Postmortem SLA", "SEV-1 Escalation SLA"],
            "people": ["Marcus Vance"],
        },
        "tags": ["runbook", "incident", "sev1", "sev2", "escalation", "postmortem"],
        "lifecycle_status": "ACTIVE",
        "superseded_by": None,
        "conflicts_with": [],
        "relationship": {
            "status": "NEW",
            "target_id": None,
            "target_title": None,
            "explanation": "Organization-wide incident response and escalation runbook.",
            "severity": "none",
        },
        "content": """# RUN-012: NovaPay SEV-1 & SEV-2 Incident Escalation Runbook

- **Document ID:** 11-novapay-incident-escalation-runbook
- **Date:** 2025-12-08
- **Project:** Core Infra
- **Author:** Marcus Vance (Head of Platform & SRE)

## Severity Matrix
- **SEV-1 (Critical):** Checkout failure rate > 5%, p99 latency > 2,000ms for > 5 minutes, or active security breach.
  - **Response SLA:** Acknowledge within 5 min; assemble Incident Commander + Core SRE + VP Engineering within 15 min.
- **SEV-2 (High):** Non-critical dashboard degradation or latency 650ms–2,000ms.
  - **Response SLA:** Triage in `#inc-ops` within 1 hour.

## Follow-Up
Every SEV-1 and SEV-2 requires a blameless postmortem stored in organizational memory within **48 hours**.
""",
    },
]


LIVE_DEMO_DOC = {
    "filename": "12-atlas-checkout-latency-incident-note.md",
    "content": """# Incident Note: Project Atlas Checkout v2 Peak Latency Spikes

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
""",
}


def build_seed_store() -> dict[str, Any]:
    """Build the clean pre-seeded memory store payload from PRE_SEEDED_DOCS."""
    memories = []
    for doc in PRE_SEEDED_DOCS:
        memories.append(
            {
                "id": doc["id"],
                "doc_id": doc["filename"],
                "title": doc["title"],
                "date": doc["date"],
                "project": doc["project"],
                "author": doc["author"],
                "doc_type": doc["doc_type"],
                "role_visibility": doc["role_visibility"],
                "summary": doc["summary"],
                "key_decisions": doc["key_decisions"],
                "lessons_learned": doc["lessons_learned"],
                "entities": doc["entities"],
                "tags": doc["tags"],
                "raw_text": doc["content"],
                "lifecycle_status": doc["lifecycle_status"],
                "superseded_by": doc["superseded_by"],
                "conflicts_with": doc["conflicts_with"],
                "relationship": doc["relationship"],
                "ingested_at": f"{doc['date']}T10:00:00Z",
            }
        )
    return {
        "version": "1.0",
        "organization": "NovaPay",
        "memories": memories,
    }


def generate_all() -> None:
    """Write all 12 NovaPay markdown docs and seed both JSON memory stores."""
    PRE_SEEDED_DIR.mkdir(parents=True, exist_ok=True)
    LIVE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    for doc in PRE_SEEDED_DOCS:
        target = PRE_SEEDED_DIR / doc["filename"]
        target.write_text(doc["content"], encoding="utf-8")

    live_target = LIVE_UPLOAD_DIR / LIVE_DEMO_DOC["filename"]
    live_target.write_text(LIVE_DEMO_DOC["content"], encoding="utf-8")

    seed_payload = build_seed_store()
    serialized = json.dumps(seed_payload, indent=2, ensure_ascii=False)
    SEED_STORE_PATH.write_text(serialized, encoding="utf-8")
    MEMORY_STORE_PATH.write_text(serialized, encoding="utf-8")

    print(f"Generated {len(PRE_SEEDED_DOCS)} pre-seeded docs in {PRE_SEEDED_DIR}")
    print(f"Generated live demo upload doc in {live_target}")
    print(f"Seeded {SEED_STORE_PATH} and {MEMORY_STORE_PATH} ({len(seed_payload['memories'])} memories)")


if __name__ == "__main__":
    generate_all()
