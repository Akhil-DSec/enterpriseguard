# Future improvements

1. **Authentication and RBAC** — login with hashed passwords and roles
   (admin, risk analyst, auditor, read-only), as built in SecureGRC.
2. **Write API** — authenticated POST/PATCH endpoints for risks, vendors,
   remediation; audit logging of every change.
3. **PostgreSQL migration** — documented but untested; move the schema to
   PostgreSQL with Alembic migrations.
4. **Live Splunk verification** — run the 10 SPL queries, import the
   dashboard XML, create the 2 alerts, and take real screenshots on a
   Splunk trial (see `spl/README.md`).
5. **Standard questionnaires** — replace the custom 50-point questionnaire
   with SIG Lite / CAIQ mappings.
6. **BIA workflow** — guided BIA interviews, dependency mapping, and
   continuity plan test scheduling with reminders.
7. **PDF executive reports** — reportlab is already a dependency; generate
   the executive summary as a formatted PDF.
8. **Vendor contract expiry alerts** — scheduled checks for contracts and
   access reviews coming due.
9. **Risk trend history** — snapshot risk scores over time instead of only
   the current register.
10. **Streamlit dashboard screenshots** — done: real screenshots of the
    live dashboard and Vendors page are in `docs/screenshots/`
    (dashboard.png, vendors.png).
