# RUN-012: NovaPay SEV-1 & SEV-2 Incident Escalation Runbook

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
