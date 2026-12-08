# Limitations — what EnterpriseGuard is NOT

- **Synthetic data only.** Acme Holdings, all 15 vendors, all people, and
  all numbers are invented. Nothing here is a real vendor assessment, a
  real audit, or a real incident.
- **No certification or compliance claim.** NIST CSF 2.0 and ISO/IEC
  27001:2022 mappings are readiness/gap tracking in a lab. They are not
  ISO 27001 certification, not a SOC 2 examination, and not evidence of
  compliance with any law or standard.
- **No Splunk live test.** Splunk was not installed or run here. No SPL
  query, dashboard, or alert has been executed on a real Splunk instance.
  The HEC client defaults to SIMULATED; `spl/README.md` lists exactly
  what remains to test on a real Splunk trial.
- **No authentication.** The Streamlit app has no login; the FastAPI API
  is read-only and unauthenticated. Do not expose either to a network
  with real data.
- **Real dashboard screenshots.** `docs/screenshots/dashboard.png` and
  `docs/screenshots/vendors.png` are screenshots of the running Streamlit
  dashboard; the other charts in `docs/screenshots/` are real matplotlib
  charts from the seeded database.
- **Seeded figures are self-consistency checks.** Counts and scores prove
  the code works on its own data; they are not detection accuracy,
  performance benchmarks, or business impact.
- **No PostgreSQL migration tested.** The schema is SQLite; PostgreSQL is
  a documented future improvement.
- **Risk scoring is a simple 1–5 × 1–5 model.** It is a common textbook
  convention, not an employer's risk methodology.
- **Vendor risk tiers come from a 50-point questionnaire I wrote.** They
  are not a recognised assessment standard (e.g. SIG, CAIQ) and must not
  be presented as one.
