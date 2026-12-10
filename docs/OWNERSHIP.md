# Ownership

EnterpriseGuard was built by me (Akhil Reddy Bade) as a portfolio lab project in
December 2026. I designed the data model, wrote all Python source code,
the Streamlit dashboard, the FastAPI API, the Splunk HEC client and SPL
artefacts, the seed dataset, and all 49 tests, and I ran and verified the
tests, the Streamlit smoke test, and the FastAPI smoke test myself.

## What I can explain live (30 seconds per file)

- `src/models.py` — the scoring rules: risk = likelihood × impact, vendor
  tiers from questionnaire %, BIA tiers from RTO.
- `src/database.py` — 12-table SQLite schema and seeding.
- `src/vendors.py` — vendor risk tier from the latest assessment, and the
  7-step onboarding workflow.
- `src/splunk_hec.py` — HEC client that stays SIMULATED until a real
  connection test succeeds.
- `scripts/seed_data.py` — the fictional Acme Holdings dataset.
- `app.py` — 10 Streamlit pages, every KPI read live from the database.

## What is NOT mine / NOT real

- No real vendor was assessed; all 15 vendors are fictional.
- No real audit, certification, or compliance result is claimed.
- Splunk was not installed or run; the integration is configured and
  code-tested, not live-verified (see `spl/README.md`).
- The NIST CSF 2.0 and ISO 27001:2022 control lists are my learning
  summaries of the frameworks, not an auditor's control set.
