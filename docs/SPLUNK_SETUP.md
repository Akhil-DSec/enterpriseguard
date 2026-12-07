# Splunk Setup — connecting EnterpriseGuard to a real Splunk (Windows)

> **Status: NOT TESTED HERE.** Every step below must be run on your own
> PC. No Splunk instance exists in this environment, no Splunk account
> exists here, and no live connection has been verified. Until you
> complete these steps and the app shows **REAL**, EnterpriseGuard runs
> in **SIMULATED** mode with synthetic events — that is the honest default.

## Step 1 — Splunk Enterprise trial [NOT TESTED HERE]

1. Go to https://www.splunk.com and create a free account.
2. Download **Splunk Enterprise** (trial: 60 days, 500 MB/day, no credit
   card; then converts to Splunk Free, which has no alerting — do the
   alert demo inside the 60 days).
3. Install with defaults (Splunk Web on port 8000). Create an admin
   account and write the password down.
4. Open http://localhost:8000 and sign in.

## Step 2 — Create the `ent_sec` index [NOT TESTED HERE]

In Splunk Web: **Settings → Indexes → New Index**, name `ent_sec`.
This matches `spl/indexes.conf`.

## Step 3 — Enable HEC and create a token [NOT TESTED HERE]

1. **Settings → Data Inputs → HTTP Event Collector → Global Settings**:
   All Tokens Enabled, Default Index `ent_sec`, HTTP Port 8088.
2. **New Token**: name `enterpriseguard`, source type `ent:event`
   (type it in if not listed), allowed/default index `ent_sec`.
3. Copy the token — it is shown once. Treat it like a password.

## Step 4 — Set environment variables [NOT TESTED HERE]

```powershell
$env:SPLUNK_HEC_URL = "https://localhost:8088"
$env:SPLUNK_HEC_TOKEN = "paste-your-token-here"
# SPLUNK_VERIFY_SSL defaults to false (trial uses a self-signed cert)
```

Never commit the token to Git. Never paste it into chat.

## Step 5 — Run EnterpriseGuard and test [NOT TESTED HERE]

```powershell
cd <your-enterpriseguard-folder>
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

Open the **Splunk Integration** page and press **Test Splunk connection**.
Success flips the status to REAL and sends one `hec_test` event. Failure
shows the exact error (e.g. connection refused). Press **Send test vendor
incident event** to send a `vendor_incident` event for VEN-003.

## Step 6 — Run the SPL queries and import the dashboard [NOT TESTED HERE]

1. In Splunk Search, run the queries in `spl/queries.spl` against
   `index=ent_sec`.
2. Import `spl/dashboard.xml` as a dashboard.
3. Create the 2 alerts from `spl/alerts.md`.
4. Take screenshots of the dashboard and search results and save them
   under `docs/screenshots/` with the date and Splunk version.

## Troubleshooting [NOT TESTED HERE]

| Symptom | Likely cause | Fix |
|---|---|---|
| connection refused | Splunkd not running, or wrong port | Start the Splunk service; check HEC port 8088 |
| HTTP 403 | Token wrong/disabled, or HEC globally disabled | Re-copy the token; check Global Settings |
| HTTP 400 / events not in `ent_sec` | Index missing or token default index differs | Create the index; check token settings |
| Page stays SIMULATED after a good test | App restarted — REAL is per-session | Press Test again after each restart |

## What this does NOT do

- It does not pull historical Splunk data back into EnterpriseGuard
  (HEC is send-only).
- It does not make the synthetic events "real" — they stay local in
  SQLite and labelled SIMULATED until real data is ingested.
- It does not provide ISO 27001 certification or a SOC 2 examination.
