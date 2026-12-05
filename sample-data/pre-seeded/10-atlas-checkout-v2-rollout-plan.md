# PRD-038: Project Atlas Checkout v2 Canary Rollout Plan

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
