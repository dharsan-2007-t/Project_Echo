# POL-007: NovaPay Core Infra Production Deployment & Friday Freeze Policy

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
