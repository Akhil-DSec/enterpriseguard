# Technical documentation

## Modules (`src/`)

| Module | Responsibility |
|---|---|
| `database.py` | SQLite schema (12 tables), `init_db`, `table_counts` |
| `models.py` | Pure scoring/classification: risk score & level, residual, vendor tier, questionnaire %, data classification, BIA tier & validation, overdue, severity rank, onboarding flow, access-review outcome |
| `assets.py` | Asset listing/filtering, classification counts, restricted assets |
| `vendors.py` | Vendor inventory, latest assessment, vendor detail, questionnaire scoring, onboarding status, overdue access reviews |
| `risk.py` | Risk listing, by-level/by-category, top risks, average score, inherent/residual computation |
| `bia.py` | BIA functions, tier validation, continuity risks, untested plans |
| `policies.py` | Policy listing, due-review detection, control listing/coverage/gaps |
| `controls.py` | Re-exports control functions for independent import |
| `remediation.py` | Remediation listing, overdue detection (severity-sorted), summary |
| `reports.py` | Executive summary dict/Markdown/JSON, vendor risk report + CSV, BIA report |
| `splunk_hec.py` | HEC client (stdlib urllib), SIMULATED default, REAL after test |

## App pages (`app.py`)

Executive Dashboard, Asset Inventory, Vendors & Third-Party Risk,
Risk Register, Controls, Policies, Business Impact Analysis, Remediation,
Executive Reports, Splunk Integration. All KPIs are computed from the
live database on every page load.

## API (`api.py`)

Read-only FastAPI: `/health`, `/dashboard`, `/assets`, `/vendors`,
`/vendors/{id}`, `/risks`, `/controls`, `/policies`, `/bia`,
`/remediation`. Run with `uvicorn api:app --port 8001`.

## Seed data (`scripts/seed_data.py`)

Fictional "Acme Holdings": 40 assets, 15 vendors (3 critical), 15
assessments (3 onboarding), 10 questionnaires, 8 access reviews, 20 risks,
50 controls (25 NIST CSF 2.0 + 25 ISO 27001:2022), 12 policies, 6 BIA
functions, 5 continuity risks, 10 remediation items, 6 security events.
Deterministic — re-running the script recreates the same database.

## Diagrams (`scripts/make_diagrams.py`)

Generates `docs/architecture.png` and 4 charts in `docs/screenshots/`
from the live seeded database (risks by level, assets by classification,
vendors by risk tier, remediation by severity).

## Troubleshooting

- **"no such table"**: run `python scripts/seed_data.py` first.
- **Streamlit port in use**: `streamlit run app.py --server.port 8502`.
- **Splunk stays SIMULATED**: expected without a Splunk instance; see
  `spl/README.md`. A failed test returns the exact error (e.g. connection
  refused) instead of flipping to REAL.
- **Tests fail on import**: run pytest from the project root with the
  project venv active.
