# EnterpriseGuard — Splunk integration

Status: **SIMULATED in this environment.** No Splunk instance is installed
here and no live search, dashboard, or alert has been executed. The HEC
client (`src/splunk_hec.py`) defaults to SIMULATED and only reports REAL
after a successful `test_connection()` in the current process.

## What exists here

- `indexes.conf` — index `ent_sec`
- `sourcetypes.conf` — `ent:vendor`, `ent:risk`, `ent:event`
- `queries.spl` — 10 SPL searches (q01–q10)
- `dashboard.xml` — 4-panel executive dashboard (Simple XML)
- `alerts.md` — 2 saved-search alert definitions

## Event format

Events are JSON sent to HEC (`/services/collector/event`) with fields:
`index=ent_sec`, `sourcetype` (`ent:vendor` / `ent:risk` / `ent:event`),
and an `event` object with `event_type`, `vendor_id` (when applicable),
`severity`, and `summary`. Example:

```json
{"index": "ent_sec", "sourcetype": "ent:vendor",
 "event": {"event_type": "vendor_incident", "vendor_id": "VEN-003",
           "severity": "High",
           "summary": "ManagedIT privileged access review overdue 40 days"}}
```

## Field extraction

Fields are extracted from the JSON event payload by Splunk's automatic
JSON parsing (`INDEXED_EXTRACTIONS = JSON` is the recommended setting for
HEC JSON inputs; the sourcetype definitions here rely on Splunk's default
JSON handling). Verify in Splunk Web after first ingestion: the fields
`event_type`, `vendor_id`, `severity`, `summary` should appear as
searchable fields.

## What remains to test (on a real Splunk trial)

1. Install Splunk Enterprise trial; create index `ent_sec`.
2. Enable HEC, create a token, set `SPLUNK_HEC_URL` / `SPLUNK_HEC_TOKEN`.
3. Run the app, press **Test Splunk connection**, confirm mode flips REAL.
4. Send a test vendor incident; run q01–q10 in Search & Reporting.
5. Import `dashboard.xml`; create the 2 alerts from `alerts.md`.
6. Take screenshots of the dashboard and search results.
