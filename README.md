# EnterpriseGuard — Business Security and Third-Party Risk Management

An enterprise-style business security platform for a fictional conglomerate,
**Acme Holdings**. It tracks business assets and data classification,
third-party vendors and their risk, the risk register, security controls
(NIST CSF 2.0 / ISO 27001:2022 readiness), policies, business impact analysis
(BIA) and business continuity risk, remediation, and executive reporting —
with Splunk HEC integration (simulated by default).

> **Synthetic data only.** Every company, vendor, person, and number in the
> seeded database is invented. This is a lab demonstration, not a real vendor
> assessment, audit, certification, or compliance result.

## Dashboard & Architecture

![EnterpriseGuard dashboard](docs/screenshots/dashboard.png)

![EnterpriseGuard architecture](docs/architecture.png)

The dashboard above is a screenshot of the Streamlit app running against
the seeded database. The architecture diagram shows the data flow from the
seeded SQLite database through the domain modules to the Streamlit
dashboard, the read-only FastAPI API, and the Splunk HEC client.

## What it does

- **Executive dashboard** — KPIs computed live from SQLite (assets, vendors,
  open risks, control gaps, remediation, BIA).
- **Asset inventory** — 40 assets with data classification
  (Public / Internal / Confidential / Restricted) and criticality.
- **Vendor risk** — 15 vendors (3 critical), questionnaire scoring,
  onboarding assessment workflow, latest risk tier per vendor, third-party
  access reviews.
- **Risk register** — 20 risks, 1–5 likelihood × impact scoring, inherent vs
  residual risk, treatments, owners, due dates.
- **Controls** — 50 controls (25 NIST CSF 2.0, 25 ISO 27001:2022 Annex A),
  readiness/gap tracking. *Readiness only — never certification.*
- **Policies** — 12 policies with owners, versions, approval status, review
  dates.
- **BIA / continuity** — 6 business functions with RTO/RPO/MTD and
  criticality tiers, 5 continuity risks, plan testing status.
- **Remediation** — 10 items with severity, owner, due date, overdue
  detection.
- **Reports** — executive summary (Markdown/JSON), vendor risk report (CSV),
  BIA report (Markdown), downloadable from the dashboard.
- **Splunk** — HEC client (`src/splunk_hec.py`, stdlib only), index `ent_sec`,
  sourcetypes `ent:vendor` / `ent:risk` / `ent:event`, 10 SPL queries,
  4-panel dashboard XML, 2 saved-search alerts. Default mode SIMULATED;
  REAL only after a successful in-session connection test.
- **FastAPI** — read-only endpoints (`/health`, `/dashboard`, `/assets`,
  `/vendors`, `/risks`, `/controls`, `/policies`, `/bia`, `/remediation`).

## Verified results (2026-12-07)

| Check | Result |
|---|---|
| pytest | **49 passed in 0.90s** |
| Streamlit smoke test | **HTTP 200** |
| FastAPI `/health` | `{"status": "ok", "splunk": {"mode": "SIMULATED", ...}}` |
| Seeded data | 40 assets, 15 vendors, 20 risks, 50 controls, 12 policies, 6 BIA functions, 10 remediation items |
| Risk levels | High 6, Medium 12, Low 2 (avg open score 9.6) |
| Vendor risk tiers | Low 8, Medium 6, High 1, Critical 0 |
| Controls | Implemented 30, Partial 12, Gap 8 |
| Remediation | 9 open, 1 completed (10.0%), 0 overdue as of 2026-12-07 |

## QA, Rule Tuning, and Edge-Case Resolution

The test suite caught real defects during development, and each one was
fixed and locked in with a regression test before the suite went green:

| Finding | Resolution |
|---|---|
| First run: 42 passed, 7 failed — 6 wrong test expectations (Restricted assets 9 not 8; NIST Implemented 25 not 15; ISO Gap 8 not 3; untested plans 3 not 4; no Critical risks in seed; no Critical vendor tier in seed) | Expectations corrected to match the seeded data; tests now assert the verified figures |
| `vendors.onboarding_status()` returned `next: None` for stage "Approved" instead of "Onboarded" | Real bug fixed in `src/vendors.py`; the test now asserts Approved → next Onboarded |
| Splunk HEC failure path: dummy token, no Splunk running | `test_connection()` returns connection refused, mode stays SIMULATED, and the app does not crash |

Final state: **49 passed, 0 failed** (re-verified 49 passed in 0.27s).
Full detail: `docs/TEST_RESULTS.md`, `docs/TEST_CASES.md`.

## Known Limitations & Production Considerations

- **Deterministic seeded datasets.** The seeded data uses fixed, known
  values so rule thresholds and scoring can be verified exactly and
  regressions caught in CI. That determinism does not model low-and-slow
  evasion: a production deployment would need rolling baselines, stateful
  entity risk scoring, or UEBA-style behavioural analytics to detect
  activity spread thinly over time.
- **Splunk validated offline, not live.** The `.conf` files, SPL queries,
  dashboard XML, and HEC client are validated for schema/syntax and safe
  fallback behaviour (SIMULATED mode when no Splunk is reachable). No live
  Splunk search, dashboard, or alert has been executed. `spl/README.md`
  and `docs/SPLUNK_SETUP.md` document what remains to verify against a
  live Splunk Enterprise instance (Docker trial), including index/sourcetype
  creation, HEC token setup, and the first ingestion check.
- See `docs/LIMITATIONS.md` for the full list (synthetic data only, no
  certification claim, no authentication).

## Quick start

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/seed_data.py
.venv/bin/streamlit run app.py
# FastAPI (separate terminal):
.venv/bin/uvicorn api:app --port 8001
```

## Project layout

```
app.py                  Streamlit dashboard (10 pages)
api.py                  FastAPI read-only API
src/                    database, models, assets, vendors, risk, bia,
                        policies, controls, remediation, reports, splunk_hec
scripts/seed_data.py    Seeds the fictional Acme Holdings dataset
scripts/make_diagrams.py  Architecture diagram + charts from real data
spl/                    indexes.conf, sourcetypes.conf, queries.spl (10),
                        dashboard.xml, alerts.md, README.md
tests/                  49 pytest tests
docs/                   Architecture, install, technical, test results,
                        limitations, ownership
data/enterpriseguard.db SQLite database (created by seed_data.py)
```

## Docs

- `docs/ARCHITECTURE.md` — design and data model
- `docs/INSTALLATION.md` — setup steps
- `docs/TECHNICAL.md` — module reference
- `docs/TEST_CASES.md` / `docs/TEST_RESULTS.md` — what is tested, real output
- `docs/LIMITATIONS.md` — what this is not
- `docs/OWNERSHIP.md` — authorship and scope
- `DEVELOPMENT_LOG.md` — build log, including failures found and fixed
- `docs/SPLUNK_SETUP.md` — live Splunk trial setup (not yet tested here)
- `spl/README.md` — Splunk ingestion, field extraction, remaining tests

## Contact

Questions or opportunities: akhil.cyg@gmail.com
