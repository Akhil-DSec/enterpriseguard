# Development log — EnterpriseGuard

## 2026-12-07 — Build session

- Scaffolded project under `Cybersecurity-Industry-Portfolio/enterpriseguard/`
  with venv (streamlit, pandas, plotly, fastapi, uvicorn, pytest,
  matplotlib, reportlab).
- Wrote `src/database.py` (12-table schema), `src/models.py` (pure scoring),
  and domain modules: assets, vendors, risk, bia, policies, controls,
  remediation, reports, splunk_hec.
- Wrote `scripts/seed_data.py`: fictional Acme Holdings — 40 assets,
  15 vendors (3 critical), 20 risks, 50 controls, 12 policies, 6 BIA
  functions, 10 remediation items.
- Wrote `app.py` (10 Streamlit pages) and `api.py` (read-only FastAPI).
- Wrote Splunk artefacts: `spl/indexes.conf` (ent_sec),
  `spl/sourcetypes.conf` (ent:vendor/risk/event), 10 SPL queries,
  dashboard XML, 2 alerts, `spl/README.md`.
- Wrote 49 pytest tests. First run: 42 passed, 7 failed — 6 were wrong
  test expectations (Restricted assets 9 not 8; NIST Implemented 25 not
  15; ISO Gap 8 not 3; plans untested 3 not 4; no Critical risks in seed;
  no Critical vendor tier in seed) and 1 was a real bug in
  `vendors.onboarding_status()` (Approved treated as terminal).
  Fixed the bug and the expectations; re-ran: **49 passed in 0.27s**
  (first passing run 0.90s).
- Generated diagrams with `scripts/make_diagrams.py`: architecture.png
  (110,869 bytes) + 4 charts from the live seeded database.
- Streamlit smoke test: HTTP 200. FastAPI smoke test: `/health` ok,
  SIMULATED; `/vendors?criticality=Critical` and `/dashboard` return
  live data.
- Wrote docs: README, ARCHITECTURE, INSTALLATION, TECHNICAL, TEST_CASES,
  TEST_RESULTS, LIMITATIONS, FUTURE, OWNERSHIP, INTERVIEW_PREP (30 Q&A),
  RESUME (7 bullets), LINKEDIN.
