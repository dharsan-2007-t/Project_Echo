# ENG-019: Core Infra OpenTelemetry & Tier-0 Checkout SLO Guidelines

- **Document ID:** 08-core-infra-observability-otel-guidelines
- **Date:** 2025-10-03
- **Project:** Core Infra
- **Author:** Marcus Vance (Head of Platform & SRE)

## Requirements
- Every NovaPay service must export OpenTelemetry spans with `merchant_id` (hashed) and `traceparent` propagation.
- **Tier-0 Checkout SLO:** `p99 < 500ms` measured at the API gateway over a rolling 5-minute window; alert triggers at `p99 > 650ms` for 3 consecutive minutes.
