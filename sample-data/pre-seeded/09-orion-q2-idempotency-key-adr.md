# ADR-024: Payment Idempotency-Key Handling in Project Orion

- **Document ID:** 09-orion-q2-idempotency-key-adr
- **Date:** 2025-11-19
- **Project:** Project Orion
- **Author:** Priya Patel (Senior SRE, Project Orion)

## Decision
All mutating payment endpoints (`POST /v2/charges`, `POST /v2/refunds`) require an `Idempotency-Key` header (UUIDv4).

- Acquire a short Redis distributed lock (`SET NX PX 10000`) per `(merchant_id, idempotency_key)` before executing ledger writes.
- Persist the final serialized status and body in PostgreSQL for **24 hours**.
- Reject mismatched request bodies reusing the same key with `HTTP 409 Conflict`.
