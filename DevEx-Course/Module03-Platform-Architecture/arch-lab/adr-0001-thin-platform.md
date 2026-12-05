# ADR 0001: Start with the thinnest viable platform

Status: accepted
Date: 2026-12-05

## Context
Module 2 measured developer friction. The worst pain is `deploy_yaml`, already removed by the Module 1 golden path.
A new team (checkout) needs a safe environment now.

## Decision
Build, in order: (1) team tenancy as code, (2) build automation, (3) a developer portal.
Do not build messaging, data services or a service mesh yet — no measured pain requires them.

## Consequences
- Every team gets the same guardrails on day one (quota, Pod Security, RBAC, network policy).
- The portal arrives after CI even though the survey ranks CI higher, because later modules attach to it.
- Revisit after the next survey. If pain moves, the order moves.
