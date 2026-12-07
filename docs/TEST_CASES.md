# Test cases

49 pytest tests in `tests/test_enterpriseguard.py`. Run:
`python -m pytest tests/ -v`

## Models (pure logic)

| Test | Covers |
|---|---|
| test_risk_score_bounds / invalid | 1×1=1, 5×5=25, out-of-range and non-int rejected |
| test_risk_level_boundaries / invalid | 1/5 Low, 6/11 Medium, 12/19 High, 20/25 Critical |
| test_residual_score | 50% effectiveness halves score; clamps at 1; >0.9 rejected |
| test_vendor_risk_tier_boundaries | 24 Low, 25 Medium, 50 High, 70 Critical |
| test_questionnaire_pct | 25/50=50%, 0/50, 50/50; zero max rejected |
| test_score_questionnaire | 27/50 → 54.0% High; 9/50 → 18.0% Low |
| test_classify_data | trade secret → Restricted; PII/financial → Confidential; server → Internal; website → Public |
| test_bia_tier_for_rto | 4h Tier 1, 24h Tier 2, 72h Tier 3, 200h Tier 4 |
| test_bia_valid | RPO>RTO invalid; RTO>MTD invalid; equal values valid |
| test_overdue | past due True; due today False; completed False |
| test_severity_rank | Critical > High > Medium > Low; unknown 0 |
| test_onboarding_flow | full 7-step flow; Onboarded has no next step |

## Database / seed

- Schema creates all 12 tables, empty counts are 0.
- Seed counts: 40 assets, 15 vendors, 20 risks, 50 controls, 12 policies,
  6 BIA functions, 10 remediation, 15 assessments, 10 questionnaires,
  8 access reviews, 5 continuity risks, 6 security events.
- Every seeded risk score equals likelihood × impact and its level matches.
- Control statuses: Implemented 30, Partial 12, Gap 8.

## Domain queries (seeded DB)

- Assets: classification counts sum to 40; Restricted = 9; IT assets = 11.
- Vendors: 3 critical (VEN-001/002/003); tiers Low 8 / Medium 6 / High 1;
  vendor detail for VEN-003; onboarding Approved → next Onboarded;
  overdue access reviews (vendors with no review are overdue).
- Risks: by-level {High 6, Medium 12, Low 2}; top-5 sorted by score;
  average score in range; inherent/residual computation.
- BIA: 6 functions sorted by RTO; every function validates
  (RPO ≤ RTO ≤ MTD) and its tier matches its RTO; 3 plans untested;
  5 continuity risks with consistent scores.
- Policies/controls: no policies due review on 2026-12-07; NIST
  Implemented 25; ISO Gap 8; 20 control gaps; framework filters return
  25 each.
- Remediation: summary 10 total / 9 open / 1 completed / 10.0%;
  no overdue items on 2026-12-07; overdue list on 2027-01-01 is
  severity-sorted with Critical first.
- Reports: executive summary figures; Markdown contains header and
  "Synthetic"; vendor CSV has 16 lines (header + 15 vendors).

## Splunk HEC client

- Default mode SIMULATED, no token configured.
- Sending without a live connection returns simulated, no network call.
- `test_connection()` with a dummy token fails (connection refused) and
  mode stays SIMULATED.
