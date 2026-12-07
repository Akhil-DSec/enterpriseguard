# Interview Prep — EnterpriseGuard

GitHub: https://github.com/Akhil-DSec/enterpriseguard
Stack: Python, Streamlit, FastAPI, SQLite, pandas, Plotly, Splunk HEC, pytest.
Tests: 49 pytest tests passing. All data synthetic (fictional Acme Holdings).

## 2-minute recruiter explanation

"EnterpriseGuard is a business security and third-party risk platform I
built for a fictional company, Acme Holdings. It tracks 40 business assets
with data classification, 15 vendors with risk scores and onboarding
assessments, a 20-risk register, 50 security controls mapped to NIST CSF 2.0
and ISO 27001, 12 policies, and a business impact analysis with RTO and RPO
for six functions. It has an executive dashboard, a read-only FastAPI API,
and a Splunk integration that sends vendor incidents and control failures
to an index I designed — simulated by default, because I didn't have a live
Splunk instance here. Everything is tested: 49 pytest tests, plus a
Streamlit smoke test and an API smoke test, all passing."

## 5-minute technical demonstration

1. **Dashboard (1 min):** Open the Streamlit app. Show the executive KPIs
   — 40 assets, 15 vendors with 3 critical, 20 open risks, 20 control gaps,
   9 open remediation items — all computed live from SQLite, not hard-coded.
2. **Vendor risk (1 min):** Open Vendors. Show the vendor risk report: 3
   critical vendors, tiers Low 8 / Medium 6 / High 1. Open ManagedIT
   Partners (VEN-003): latest assessment 55% → High tier, with the finding
   "privileged access review overdue 40 days" and the MFA gap. Show the
   onboarding workflow: Intake → Questionnaire → Assessment → Review →
   Approved → Onboarded.
3. **Risk + BIA (1 min):** Risk Register sorted by score; top risk is
   phishing at 16. BIA page: order processing has RTO 4h / RPO 1h, Tier 1
   Critical; show the 3 continuity plans not yet tested.
4. **Controls + remediation (1 min):** Controls page: 50 controls, 20 gaps.
   Explain NIST CSF 2.0 vs ISO 27001:2022 mapping is readiness tracking,
   not certification. Remediation: 10 items, 0 overdue on 2026-12-07,
   severity-sorted.
5. **Splunk + API (1 min):** Splunk page shows SIMULATED; explain the HEC
   client only flips to REAL after a successful connection test, and that
   the 10 SPL queries, dashboard XML, and 2 alerts in `spl/` are ready for
   a real trial. Show `curl /health` and `/dashboard` returning live JSON.

## 30 technical Q&A

**Q1. What problem does EnterpriseGuard solve?**
A: It gives a small security team one place to see assets, vendor risk,
risks, controls, policies, BIA, and remediation — instead of spreadsheets
that drift apart. In the lab it demonstrates how those domains connect:
a vendor assessment finding becomes a remediation item, which links to a
risk.

**Q2. Why SQLite instead of PostgreSQL?**
A: Single-file lab database, zero setup, schema is plain portable SQL.
PostgreSQL is the documented next step for multi-user use.

**Q3. How does the risk scoring work?**
A: Likelihood 1–5 × impact 1–5 = score 1–25. Critical ≥ 20, High ≥ 12,
Medium ≥ 6, Low < 6. Residual = inherent × (1 − treatment
effectiveness), clamped to 1–25.

**Q4. How is vendor risk scored?**
A: A 50-point security questionnaire; the percentage of risk points found
maps to a tier: ≥70 Critical, ≥50 High, ≥25 Medium, else Low. The latest
assessment per vendor determines its current tier.

**Q5. Walk me through the vendor onboarding workflow.**
A: Seven stages: Intake → Questionnaire Sent → Questionnaire Received →
Risk Assessment → Security Review → Approved → Onboarded. The app stores
onboarding assessments and reports the current stage and next step; three
vendors in the seed data completed onboarding.

**Q6. What is a BIA and what did you implement?**
A: Business Impact Analysis identifies critical functions and their
recovery targets. I implemented 6 functions with RTO/RPO/MTD and
criticality tiers derived from RTO, plus 5 continuity risks and plan
testing status.

**Q7. How do RTO, RPO, and MTD relate?**
A: RPO (max data loss) ≤ RTO (max downtime) ≤ MTD (max tolerable
downtime). The code validates this — `bia_valid()` rejects RPO > RTO or
RTO > MTD — and every seeded function passes validation.

**Q8. What frameworks do the controls map to?**
A: NIST CSF 2.0 (25 controls across Govern, Identify, Protect, Detect,
Respond, Recover) and ISO/IEC 27001:2022 Annex A (25 controls). Status is
Implemented / Partial / Gap — readiness tracking only.

**Q9. Is this ISO 27001 certified?**
A: No. It tracks readiness against the frameworks. I never claim
certification, an audit, or an independent examination — that's stated in
LIMITATIONS.md.

**Q10. How does the Splunk integration work?**
A: `src/splunk_hec.py` is a stdlib-urllib HEC client. It posts JSON events
to index `ent_sec` with sourcetypes `ent:vendor`, `ent:risk`, `ent:event`.
Default mode is SIMULATED; it becomes REAL only after a successful
`test_connection()` in the current process.

**Q11. Why SIMULATED by default?**
A: So a missing Splunk instance can never be mistaken for a live
integration. The failure path was tested: dummy token, no Splunk running
→ connection refused, mode stays SIMULATED, app doesn't crash.

**Q12. What SPL queries did you write?**
A: 10 queries in `spl/queries.spl`: vendor incidents, high/critical
incidents, control failures by framework, overdue remediation, incidents
over time, critical vendors with incidents, HEC test events, risk events
by category, all events for one vendor, daily volume by sourcetype.

**Q13. What does the Splunk dashboard contain?**
A: A 4-panel Simple XML dashboard: vendor incidents by severity (pie),
control failures by framework (bar), incidents over time (line), and a
recent-incidents table.

**Q14. What alerts did you define?**
A: Two saved-search alerts: (1) any Critical vendor incident — real-time,
email the security team; (2) any High/Critical vendor assessment —
hourly, email the third-party risk owner. Neither has run on live Splunk.

**Q15. How is data classified?**
A: Four tiers: Public, Internal, Confidential (PII/financial), Restricted
(trade secrets). Most sensitive flag wins; the seed data has 9 Restricted
assets, including the trade-secret formula vault.

**Q16. How do you detect overdue remediation?**
A: An item is overdue when its due date is before today and its status is
still Open. The list is sorted highest severity first. On 2026-12-07
there are 0 overdue items; on 2027-01-01 the test expects ≥3, Critical
first.

**Q17. What does the FastAPI API expose?**
A: Read-only endpoints: `/health`, `/dashboard`, `/assets`, `/vendors`,
`/vendors/{id}`, `/risks`, `/controls`, `/policies`, `/bia`,
`/remediation`. Verified with curl: `/health` returns status ok and the
Splunk mode.

**Q18. How did you test it?**
A: 49 pytest tests: pure-logic tests for scoring boundaries, seeded-DB
tests for every domain query, report tests, and HEC failure-path tests.
Plus a Streamlit smoke test (HTTP 200) and FastAPI smoke tests.

**Q19. What bug did testing catch?**
A: `onboarding_status()` returned `next: None` for stage "Approved"
instead of "Onboarded" — the workflow treated Approved as terminal.
Fixed in `src/vendors.py`; the test now asserts Approved → Onboarded.

**Q20. How are reports generated?**
A: `src/reports.py` reads live from the DB: executive summary as a dict,
Markdown, or JSON; vendor risk report as CSV; BIA report as Markdown.
The dashboard offers Markdown and CSV downloads.

**Q21. What is third-party access review and why does it matter?**
A: Periodically checking what accounts a vendor still has and removing
dormant ones. The seed data has 8 reviews; e.g. the BPO vendor review
removed 8 agent accounts after role changes. Vendors with no review in
180 days are flagged overdue.

**Q22. How do you handle contract expiry?**
A: Vendors store contract start/end dates; expiry alerting is a
documented future improvement, not implemented yet.

**Q23. What is the difference between inherent and residual risk?**
A: Inherent risk is before controls; residual is after. E.g. phishing
inherent 16 (4×4) with 50% treatment effectiveness → residual 8. Both
are stored per risk.

**Q24. How would you add authentication?**
A: As in SecureGRC: PBKDF2-HMAC-SHA256 password hashing, role-based
access (admin, risk analyst, auditor, read-only), and audit logging of
changes. It's the first item in FUTURE.md.

**Q25. What would you change about the risk model?**
A: Add a threat/vulnerability decomposition (asset × threat ×
vulnerability), risk appetite thresholds per business unit, and trend
history — currently only the current register is stored.

**Q26. How do you know the dashboard numbers are real?**
A: Every KPI is a SQL query against the seeded database at page load —
`executive_summary()` counts rows and aggregates live. Nothing is
hard-coded; changing the data changes the dashboard.

**Q27. What is the most complex part of the code?**
A: The vendor module: latest-assessment-per-vendor logic, questionnaire
scoring, onboarding state machine, and overdue access-review detection
using date arithmetic in SQL.

**Q28. What did you deliberately NOT build?**
A: Authentication, write endpoints, PDF reports, and contract-expiry
alerts. Each is documented in FUTURE.md with a reason, rather than
half-built.

**Q29. How does this differ from SecureGRC?**
A: SecureGRC is a general GRC platform (NIST/ISO/SOC 2 readiness, audits,
Splunk simulation). EnterpriseGuard is business-focused: asset inventory
and data classification, third-party vendor lifecycle, BIA and business
continuity, executive reporting, and a real (if untested-live) Splunk HEC
client.

**Q30. What would you do first on a real Splunk trial?**
A: Create the `ent_sec` index, enable HEC, create a token, set
`SPLUNK_HEC_URL`/`SPLUNK_HEC_TOKEN`, press Test Splunk connection in the
app, send a test vendor incident, run the 10 SPL queries, import the
dashboard XML, create the 2 alerts, and take screenshots. That checklist
is in `spl/README.md`.
