# SPEC-042: Project Atlas Continuous Delivery & Friday Auto-Deploy Pipeline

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
