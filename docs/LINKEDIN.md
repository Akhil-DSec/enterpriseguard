# EnterpriseGuard — LinkedIn

## Headline addition

Business Security & Third-Party Risk Platform | Python · Streamlit · FastAPI · SQLite · Splunk HEC

## Project entry

**EnterpriseGuard — Business Security and Third-Party Risk Management**
https://github.com/Akhil-DSec/enterpriseguard

A business security platform I built for a fictional company, Acme
Holdings, to practise the full third-party risk lifecycle: 40 assets with
data classification, 15 vendors with questionnaire scoring and onboarding
assessments, a 20-risk register, 50 controls mapped to NIST CSF 2.0 and
ISO 27001:2022, business impact analysis with RTO/RPO, and executive
reporting. Splunk integration via HEC (simulated by default — no live
Splunk instance in my lab yet). 49 pytest tests passing. All data is
synthetic; no real vendor assessment or certification is claimed.

## Announcement post

I built EnterpriseGuard — a business security and third-party risk
platform — as the fourth app in my Cybersecurity Industry Portfolio.

It tracks assets and data classification, vendor risk (questionnaires,
onboarding, access reviews), a risk register, controls mapped to NIST CSF
2.0 and ISO 27001, business impact analysis, and remediation — with an
executive dashboard, a FastAPI API, and a Splunk HEC integration.

The part I'm proudest of: the Splunk client defaults to SIMULATED and
only reports REAL after a successful connection test, so a missing Splunk
instance can never be mistaken for a live integration. And testing caught
a real bug — the onboarding workflow treated "Approved" as the end of
the process instead of leading to "Onboarded".

49 pytest tests passing. All data is synthetic (fictional Acme Holdings).
Repo: https://github.com/Akhil-DSec/enterpriseguard
