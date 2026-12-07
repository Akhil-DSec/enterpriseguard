# EnterpriseGuard — Resume

**EnterpriseGuard — Business Security & Third-Party Risk Management Platform**
Python, Streamlit, FastAPI, SQLite, pandas, Plotly, Splunk HEC, pytest
| [GitHub](https://github.com/Akhil-DSec/enterpriseguard)

*Synthetic lab project — fictional company "Acme Holdings"; all vendors,
assets, risks, and figures are invented for demonstration. No real vendor
assessment, audit, or certification is claimed.*

## Resume bullets

1. Built EnterpriseGuard, a business security and third-party risk platform
   in Python/Streamlit with a 12-table SQLite model covering asset
   inventory, vendors, risk register, controls, policies, BIA, and
   remediation for a fictional 40-asset conglomerate.
2. Implemented a vendor risk lifecycle: 15-vendor inventory (3 critical),
   50-point security questionnaire scoring mapped to risk tiers,
   7-stage onboarding assessment workflow, and third-party access reviews
   with overdue detection (8 reviews seeded, 8 accounts removed in one
   BPO review).
3. Built a risk register with 1–5 likelihood × impact scoring (20 risks;
   High 6, Medium 12, Low 2; average open score 9.6), inherent vs
   residual risk, treatments, owners, and due dates, with a severity-
   sorted overdue remediation tracker (10 items, 10.0% completed).
4. Mapped 50 security controls to NIST CSF 2.0 (25) and ISO/IEC
   27001:2022 Annex A (25) with Implemented/Partial/Gap readiness
   tracking (30 implemented, 12 partial, 8 gaps) — labelled readiness
   only, never certification.
5. Implemented business impact analysis for 6 functions with validated
   RTO/RPO/MTD (RPO ≤ RTO ≤ MTD enforced in code), criticality tiers
   derived from RTO, 5 continuity risks, and continuity plan test status.
6. Integrated Splunk via a stdlib-only HEC client (index `ent_sec`,
   sourcetypes `ent:vendor`/`ent:risk`/`ent:event`) that defaults to
   SIMULATED and reports REAL only after a successful in-session
   connection test; authored 10 SPL queries, a 4-panel dashboard XML,
   and 2 saved-search alerts (not yet executed on live Splunk). Built a
   read-only FastAPI API (`/health`, `/dashboard`, `/vendors`, `/risks`,
   `/controls`, `/bia`, `/remediation`) and executive reporting
   (Markdown/JSON/CSV), verified with curl; wrote 49 pytest tests
   (all passing) covering scoring boundaries, seeded data, reports, and
   the Splunk failure path, plus Streamlit (HTTP 200) and API smoke tests.
