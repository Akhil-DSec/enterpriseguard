# EnterpriseGuard saved-search alerts (Splunk)
# Create these in Splunk Web: Settings > Searches, reports, and alerts.
# They have NOT been executed on a live Splunk instance here.

## Alert 1 — Critical vendor incident
# Search: index=ent_sec sourcetype=ent:vendor event_type=vendor_incident severity="Critical"
# Condition: number of results > 0
# Schedule: real-time (or every 5 minutes)
# Action: email the security team; severity Critical
# Purpose: immediate attention when a critical vendor has an incident.

## Alert 2 — High-risk vendor assessment completed
# Search: index=ent_sec sourcetype=ent:vendor event_type=assessment_completed risk_tier IN ("High", "Critical")
# Condition: number of results > 0
# Schedule: every 1 hour
# Action: email the third-party risk owner
# Purpose: flag vendors whose latest assessment lands in High/Critical tier.
