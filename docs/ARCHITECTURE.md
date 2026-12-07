# EnterpriseGuard — Architecture

## Overview

Three layers, one SQLite database:

```
Streamlit dashboard (app.py, 10 pages)
        │   FastAPI read-only API (api.py)
        ▼
Service layer (src/)
  assets.py · vendors.py · risk.py · bia.py · policies.py
  controls.py · remediation.py · reports.py · models.py
        │
        ▼
SQLite (data/enterpriseguard.db, 12 tables)
        │
        ▼ (optional, SIMULATED by default)
Splunk HEC (src/splunk_hec.py, stdlib urllib)
  index ent_sec · sourcetypes ent:vendor / ent:risk / ent:event
```

![Architecture](architecture.png)

## Data model (12 tables)

| Table | Rows (seeded) | Purpose |
|---|---|---|
| assets | 40 | Business asset inventory + data classification |
| vendors | 15 | Third-party vendor inventory |
| vendor_assessments | 15 | Annual / onboarding assessments with risk score + tier |
| questionnaires | 10 | Vendor security questionnaires and scores |
| access_reviews | 8 | Third-party access reviews |
| risks | 20 | Risk register (likelihood × impact, residual) |
| controls | 50 | NIST CSF 2.0 (25) + ISO 27001:2022 (25) readiness |
| policies | 12 | Security policies, versions, review dates |
| bia_functions | 6 | Business functions with RTO/RPO/MTD |
| continuity_risks | 5 | Business continuity risks per function |
| remediation | 10 | Remediation items with owner/due date/status |
| security_events | 6 | Local security event log (Splunk-bound events) |

## Scoring models

- **Risk:** likelihood (1–5) × impact (1–5) = score 1–25.
  Levels: Critical ≥ 20, High ≥ 12, Medium ≥ 6, Low < 6.
  Residual = inherent × (1 − treatment effectiveness), clamped to 1–25.
- **Vendor risk:** questionnaire risk percentage → tier:
  Critical ≥ 70, High ≥ 50, Medium ≥ 25, Low < 25.
- **Data classification:** Restricted (trade secrets) > Confidential
  (PII/financial) > Internal (systems) > Public.
- **BIA:** RTO ≤ 4h → Tier 1 Critical; ≤ 24h → Tier 2 Important;
  ≤ 72h → Tier 3 Normal; else Tier 4 Low. Valid only when
  RPO ≤ RTO ≤ MTD.
- **Onboarding workflow:** Intake → Questionnaire Sent → Questionnaire
  Received → Risk Assessment → Security Review → Approved → Onboarded.

## Splunk design

Events are JSON posted to HEC with `index=ent_sec`. Sourcetypes separate
vendor events (`ent:vendor`), risk events (`ent:risk`), and control/general
events (`ent:event`). The client defaults to SIMULATED and only flips to
REAL after a successful `test_connection()` in the current process, so a
missing Splunk instance can never be mistaken for a live integration.
10 SPL queries, a 4-panel dashboard, and 2 saved-search alerts live in
`spl/`. See `spl/README.md` for ingestion, field extraction, and the
remaining tests for a real Splunk trial.

## Decisions and trade-offs

- **SQLite, not PostgreSQL:** single-file lab database; the schema is plain
  SQL and portable. A PostgreSQL migration is documented in FUTURE.md.
- **No authentication in the Streamlit app:** the dashboard is a lab demo;
  auth (as built in SecureGRC) is a documented future improvement.
- **Read-only FastAPI:** the API exposes reads only; all writes go through
  the seed script or future admin endpoints.
- **Controls are readiness tracking:** NIST CSF 2.0 and ISO 27001:2022
  mappings show implementation status. They are not certification, an
  audit, or an independent examination.
