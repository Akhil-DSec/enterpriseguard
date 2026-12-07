"""Seed EnterpriseGuard with the fictional Acme Holdings dataset.

Everything is synthetic: invented company, vendors, people and numbers.
Run: python scripts/seed_data.py
"""

import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.database import get_connection, init_db  # noqa: E402
from src.models import risk_level, risk_score, vendor_risk_tier  # noqa: E402

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "enterpriseguard.db"
TODAY = "2026-12-07"

UNITS = ["Finance", "Operations", "Manufacturing", "Sales", "HR", "IT"]

ASSETS = [
    # asset_id, name, type, unit, owner, classification, criticality, location
    ("AST-001", "ERP System (AcmeERP)", "Application", "Finance", "D. Okafor", "Confidential", "Critical", "HQ Data Centre"),
    ("AST-002", "Financial Reporting DB", "Database", "Finance", "D. Okafor", "Restricted", "Critical", "HQ Data Centre"),
    ("AST-003", "Payment Processing Gateway", "Application", "Finance", "L. Chen", "Restricted", "Critical", "Cloud - us-east"),
    ("AST-004", "Payroll System", "Application", "HR", "M. Patel", "Confidential", "High", "Cloud - us-east"),
    ("AST-005", "HR Records Database", "Database", "HR", "M. Patel", "Confidential", "High", "Cloud - us-east"),
    ("AST-006", "Customer CRM", "Application", "Sales", "S. Novak", "Confidential", "High", "Cloud - us-east"),
    ("AST-007", "Sales Order Database", "Database", "Sales", "S. Novak", "Confidential", "High", "Cloud - us-east"),
    ("AST-008", "Manufacturing Execution System", "Application", "Manufacturing", "R. Gomez", "Internal", "Critical", "Plant 1"),
    ("AST-009", "Plant SCADA Historian", "Database", "Manufacturing", "R. Gomez", "Restricted", "Critical", "Plant 1"),
    ("AST-010", "Warehouse Management System", "Application", "Operations", "T. Wright", "Internal", "High", "Warehouse A"),
    ("AST-011", "Logistics Tracking Portal", "Application", "Operations", "T. Wright", "Internal", "Medium", "Cloud - us-east"),
    ("AST-012", "Email & Collaboration Suite", "Application", "IT", "J. Kim", "Confidential", "High", "Cloud - us-east"),
    ("AST-013", "Identity Provider (IdP)", "Application", "IT", "J. Kim", "Restricted", "Critical", "Cloud - us-east"),
    ("AST-014", "SIEM Platform", "Application", "IT", "J. Kim", "Confidential", "High", "HQ Data Centre"),
    ("AST-015", "Backup & Recovery System", "Application", "IT", "J. Kim", "Restricted", "Critical", "HQ Data Centre"),
    ("AST-016", "File Server - Finance Share", "Server", "Finance", "D. Okafor", "Confidential", "High", "HQ Data Centre"),
    ("AST-017", "File Server - HR Share", "Server", "HR", "M. Patel", "Confidential", "High", "HQ Data Centre"),
    ("AST-018", "File Server - Engineering", "Server", "Manufacturing", "R. Gomez", "Internal", "Medium", "Plant 1"),
    ("AST-019", "Public Website", "Application", "Sales", "S. Novak", "Public", "Medium", "Cloud - us-east"),
    ("AST-020", "Marketing Website CMS", "Application", "Sales", "S. Novak", "Public", "Low", "Cloud - us-east"),
    ("AST-021", "VPN Gateway", "Network", "IT", "J. Kim", "Internal", "High", "HQ Data Centre"),
    ("AST-022", "Core Firewall Cluster", "Network", "IT", "J. Kim", "Internal", "Critical", "HQ Data Centre"),
    ("AST-023", "Endpoint Fleet (1,240 laptops)", "Endpoint", "IT", "J. Kim", "Confidential", "High", "Distributed"),
    ("AST-024", "Plant 1 Workstations", "Endpoint", "Manufacturing", "R. Gomez", "Internal", "Medium", "Plant 1"),
    ("AST-025", "Trade Secret Formula Vault", "Database", "Manufacturing", "R. Gomez", "Restricted", "Critical", "HQ Data Centre"),
    ("AST-026", "R&D Prototype Designs", "Database", "Manufacturing", "R. Gomez", "Restricted", "Critical", "HQ Data Centre"),
    ("AST-027", "Supplier Portal", "Application", "Operations", "T. Wright", "Internal", "Medium", "Cloud - us-east"),
    ("AST-028", "Procurement System", "Application", "Operations", "T. Wright", "Confidential", "High", "Cloud - us-east"),
    ("AST-029", "Contract Management System", "Application", "Finance", "D. Okafor", "Confidential", "Medium", "Cloud - us-east"),
    ("AST-030", "Board Reporting Portal", "Application", "Finance", "D. Okafor", "Restricted", "High", "Cloud - us-east"),
    ("AST-031", "Data Warehouse", "Database", "IT", "J. Kim", "Confidential", "High", "Cloud - us-east"),
    ("AST-032", "BI Reporting Platform", "Application", "Finance", "D. Okafor", "Internal", "Medium", "Cloud - us-east"),
    ("AST-033", "Video Conferencing System", "Application", "IT", "J. Kim", "Internal", "Low", "Cloud - us-east"),
    ("AST-034", "Print & Scan Infrastructure", "Endpoint", "IT", "J. Kim", "Internal", "Low", "HQ Data Centre"),
    ("AST-035", "Facilities Access Control", "Application", "Operations", "T. Wright", "Internal", "Medium", "HQ Data Centre"),
    ("AST-036", "CCTV System", "Application", "Operations", "T. Wright", "Internal", "Low", "HQ Data Centre"),
    ("AST-037", "Customer Support Ticketing", "Application", "Sales", "S. Novak", "Confidential", "Medium", "Cloud - us-east"),
    ("AST-038", "E-commerce Storefront", "Application", "Sales", "S. Novak", "Confidential", "High", "Cloud - us-east"),
    ("AST-039", "Treasury Management System", "Application", "Finance", "L. Chen", "Restricted", "Critical", "HQ Data Centre"),
    ("AST-040", "Audit Log Archive", "Database", "IT", "J. Kim", "Confidential", "High", "HQ Data Centre"),
]

VENDORS = [
    # vendor_id, name, category, service, criticality, data_access, email, start, end
    ("VEN-001", "NorthStar Cloud Services", "Cloud Provider", "IaaS/PaaS hosting for ERP, CRM and data warehouse", "Critical", "Customer + financial data", "security@northstarcloud.example", "2024-01-15", "2027-01-14"),
    ("VEN-002", "PayGate Processing", "Payment Processor", "Card payment processing for storefront and POS", "Critical", "Cardholder data", "compliance@paygate.example", "2023-06-01", "2026-12-31"),
    ("VEN-003", "ManagedIT Partners", "Managed IT Services", "24x7 helpdesk, endpoint management, network monitoring", "Critical", "Admin access to endpoints + network", "security@manageditexample.com", "2024-03-01", "2027-02-28"),
    ("VEN-004", "ClearView Analytics", "Data Analytics", "BI dashboards and reporting", "High", "Aggregated sales data", "privacy@clearview.example", "2025-02-01", "2026-12-31"),
    ("VEN-005", "ShipFast Logistics", "Logistics", "Freight and last-mile delivery", "High", "Customer addresses", "ops@shipfast.example", "2023-09-01", "2026-08-31"),
    ("VEN-006", "PeopleSoft HR Cloud", "HR SaaS", "HR records and payroll processing", "High", "Employee PII", "trust@peoplesoft.example", "2024-05-01", "2027-04-30"),
    ("VEN-007", "SecureDocs e-Sign", "SaaS", "Electronic signature for contracts", "Medium", "Contract documents", "security@securedocs.example", "2025-01-10", "2026-12-31"),
    ("VEN-008", "CallCentre Plus", "BPO", "Customer support outsourcing", "High", "Customer PII", "compliance@callcentreplus.example", "2024-08-01", "2027-07-31"),
    ("VEN-009", "FactorySense IoT", "Industrial IoT", "Plant sensor telemetry and monitoring", "Medium", "Operational telemetry", "support@factorysense.example", "2025-04-01", "2027-03-31"),
    ("VEN-010", "OfficeSupplies Direct", "Procurement", "Office consumables supplier", "Low", "None", "sales@officesupplies.example", "2022-01-01", "2026-12-31"),
    ("VEN-011", "LegalWorks LLP", "Professional Services", "External legal counsel", "Medium", "Confidential legal docs", "admin@legalworks.example", "2023-01-01", "2026-12-31"),
    ("VEN-012", "AuditFirm & Co", "Professional Services", "External audit support", "Medium", "Financial records (read-only)", "engagement@auditfirm.example", "2025-01-01", "2026-12-31"),
    ("VEN-013", "ThreatIntel Feed Co", "Security Services", "Threat intelligence feeds", "Low", "None", "support@threatintel.example", "2025-06-01", "2027-05-31"),
    ("VEN-014", "CleanCo Facilities", "Facilities", "Cleaning and building maintenance", "Low", "Physical access (escorted)", "ops@cleanco.example", "2024-01-01", "2026-12-31"),
    ("VEN-015", "DataShred Secure", "Disposal", "Secure media destruction", "Medium", "Decommissioned media", "ops@datashred.example", "2024-07-01", "2027-06-30"),
]

# vendor_id, type, date, assessor, risk_score_pct, findings, recommendation, status
ASSESSMENTS = [
    ("VEN-001", "Annual", "2026-10-12", "A. Rahman", 18, "No material findings; SOC 2 Type II report reviewed.", "Renew; re-assess in 12 months.", "Completed"),
    ("VEN-002", "Annual", "2026-09-20", "A. Rahman", 32, "PCI DSS attestation valid; one medium finding on tokenisation review timing.", "Renew; track tokenisation review.", "Completed"),
    ("VEN-003", "Annual", "2026-11-02", "A. Rahman", 55, "Privileged access review overdue by 40 days; MFA not enforced on 2 admin accounts.", "Require MFA enforcement and access review before renewal.", "Completed"),
    ("VEN-004", "Annual", "2026-08-15", "K. Adeyemi", 22, "No material findings.", "Renew.", "Completed"),
    ("VEN-005", "Annual", "2026-07-30", "K. Adeyemi", 28, "Data retention clause missing from DPA addendum.", "Amend DPA; re-check in 90 days.", "Completed"),
    ("VEN-006", "Annual", "2026-10-01", "K. Adeyemi", 41, "Encryption at rest confirmed; sub-processor list out of date.", "Request updated sub-processor list.", "Completed"),
    ("VEN-007", "Onboarding", "2026-11-18", "A. Rahman", 12, "No material findings.", "Approve onboarding.", "Approved"),
    ("VEN-008", "Annual", "2026-09-05", "K. Adeyemi", 47, "Agent access to CRM broader than least privilege; training records incomplete.", "Restrict CRM roles; complete training.", "Completed"),
    ("VEN-009", "Onboarding", "2026-10-22", "A. Rahman", 30, "Device firmware update process documented.", "Approve onboarding with quarterly review.", "Approved"),
    ("VEN-010", "Annual", "2026-05-11", "K. Adeyemi", 8, "No material findings.", "Renew.", "Completed"),
    ("VEN-011", "Annual", "2026-06-20", "A. Rahman", 15, "No material findings.", "Renew.", "Completed"),
    ("VEN-012", "Annual", "2026-11-25", "A. Rahman", 20, "No material findings.", "Renew.", "Completed"),
    ("VEN-013", "Onboarding", "2026-12-01", "K. Adeyemi", 10, "No material findings.", "Approve onboarding.", "Approved"),
    ("VEN-014", "Annual", "2026-04-08", "K. Adeyemi", 5, "No material findings.", "Renew.", "Completed"),
    ("VEN-015", "Annual", "2026-08-28", "A. Rahman", 25, "Certificate of destruction sampling verified.", "Renew.", "Completed"),
]

QUESTIONNAIRES = [
    ("VEN-001", "Vendor Security Questionnaire v3", "2026-09-01", "2026-09-28", 9, 50, "Completed"),
    ("VEN-002", "Vendor Security Questionnaire v3", "2026-08-10", "2026-09-02", 16, 50, "Completed"),
    ("VEN-003", "Vendor Security Questionnaire v3", "2026-09-15", "2026-10-20", 27, 50, "Completed"),
    ("VEN-004", "Vendor Security Questionnaire v3", "2026-07-01", "2026-07-22", 11, 50, "Completed"),
    ("VEN-006", "Vendor Security Questionnaire v3", "2026-08-20", "2026-09-12", 20, 50, "Completed"),
    ("VEN-008", "Vendor Security Questionnaire v3", "2026-08-01", "2026-08-29", 23, 50, "Completed"),
    ("VEN-007", "Vendor Security Questionnaire v3", "2026-10-05", "2026-10-30", 6, 50, "Completed"),
    ("VEN-009", "Vendor Security Questionnaire v3", "2026-09-10", "2026-10-02", 15, 50, "Completed"),
    ("VEN-005", "Vendor Security Questionnaire v3", "2026-06-15", "2026-07-08", 14, 50, "Completed"),
    ("VEN-015", "Vendor Security Questionnaire v3", "2026-07-20", "2026-08-10", 12, 50, "Completed"),
]

ACCESS_REVIEWS = [
    ("VEN-003", "2026-09-15", "J. Kim", 42, 3, 39, "3 dormant admin accounts removed"),
    ("VEN-001", "2026-10-20", "J. Kim", 18, 0, 18, "No changes required"),
    ("VEN-002", "2026-09-28", "L. Chen", 12, 1, 11, "1 former employee account removed"),
    ("VEN-006", "2026-10-05", "M. Patel", 24, 2, 22, "2 contractor accounts removed"),
    ("VEN-008", "2026-08-30", "S. Novak", 65, 8, 57, "8 agent accounts removed after role change"),
    ("VEN-004", "2026-11-10", "D. Okafor", 9, 0, 9, "No changes required"),
    ("VEN-005", "2026-06-12", "T. Wright", 14, 1, 13, "1 driver account removed"),
    ("VEN-015", "2026-11-30", "J. Kim", 4, 0, 4, "No changes required"),
]

# risk_id, title, category, unit, likelihood, impact, treatment, owner, due, status, residual L/I
RISKS = [
    ("RSK-001", "Ransomware disrupts ERP and manufacturing", "Operational", "IT", 3, 5, "Mitigate", "J. Kim", "2027-03-31", "Open", 2, 4),
    ("RSK-002", "Critical vendor (cloud provider) outage", "Third-Party", "IT", 2, 5, "Mitigate", "J. Kim", "2027-01-31", "Open", 2, 4),
    ("RSK-003", "Payment processor data breach", "Third-Party", "Finance", 2, 5, "Transfer", "L. Chen", "2027-02-28", "Open", 1, 5),
    ("RSK-004", "Managed IT provider privileged access abuse", "Third-Party", "IT", 3, 4, "Mitigate", "J. Kim", "2026-12-31", "Open", 2, 3),
    ("RSK-005", "Insider theft of trade secrets", "Insider Threat", "Manufacturing", 2, 5, "Mitigate", "R. Gomez", "2027-04-30", "Open", 1, 5),
    ("RSK-006", "Phishing leads to credential compromise", "Cyber", "IT", 4, 4, "Mitigate", "J. Kim", "2027-01-31", "Open", 3, 3),
    ("RSK-007", "Unpatched internet-facing vulnerability exploited", "Cyber", "IT", 3, 4, "Mitigate", "J. Kim", "2026-12-15", "Open", 2, 3),
    ("RSK-008", "Loss of customer PII via CRM misconfiguration", "Data Protection", "Sales", 3, 4, "Mitigate", "S. Novak", "2027-02-28", "Open", 2, 3),
    ("RSK-009", "Payroll data exposure", "Data Protection", "HR", 2, 4, "Mitigate", "M. Patel", "2027-03-31", "Open", 1, 4),
    ("RSK-010", "Supply chain disruption — key logistics vendor", "Operational", "Operations", 3, 3, "Mitigate", "T. Wright", "2027-06-30", "Open", 2, 3),
    ("RSK-011", "Regulatory fine for data protection non-compliance", "Compliance", "Finance", 2, 4, "Mitigate", "D. Okafor", "2027-05-31", "Open", 2, 3),
    ("RSK-012", "BPO agent accesses customer data beyond role", "Third-Party", "Sales", 3, 3, "Mitigate", "S. Novak", "2027-01-31", "Open", 2, 2),
    ("RSK-013", "Backup failure prevents recovery", "Operational", "IT", 2, 5, "Mitigate", "J. Kim", "2027-01-15", "Open", 1, 4),
    ("RSK-014", "Plant IoT device compromise", "Cyber", "Manufacturing", 2, 4, "Mitigate", "R. Gomez", "2027-03-31", "Open", 2, 3),
    ("RSK-015", "Fraudulent wire transfer", "Financial Crime", "Finance", 2, 4, "Mitigate", "L. Chen", "2027-02-15", "Open", 1, 4),
    ("RSK-016", "Key person dependency — sole SIEM engineer", "Operational", "IT", 3, 3, "Mitigate", "J. Kim", "2027-06-30", "Open", 2, 3),
    ("RSK-017", "Cloud storage misconfiguration exposes data", "Cyber", "IT", 3, 4, "Mitigate", "J. Kim", "2026-12-20", "Open", 2, 2),
    ("RSK-018", "Outdated sub-processor list hides data flows", "Third-Party", "HR", 2, 3, "Mitigate", "M. Patel", "2027-01-31", "Open", 2, 2),
    ("RSK-019", "Physical theft from HQ data centre", "Physical", "Operations", 1, 4, "Mitigate", "T. Wright", "2027-04-30", "Open", 1, 3),
    ("RSK-020", "Media destruction vendor fails to destroy drives", "Third-Party", "IT", 1, 4, "Transfer", "J. Kim", "2027-03-31", "Open", 1, 3),
]

# control_id, name, framework, ref, description, status, owner, reviewed
NIST_CONTROLS = [
    ("GV.OC-01", "Organisational cybersecurity policy established", "GV.OC"),
    ("GV.RR-01", "Roles and responsibilities defined", "GV.RR"),
    ("GV.SC-01", "Cyber supply chain risk management policy", "GV.SC"),
    ("GV.SC-02", "Supplier risk assessed before engagement", "GV.SC"),
    ("GV.SC-03", "Contracts include cybersecurity requirements", "GV.SC"),
    ("AM-01", "Asset inventory maintained", "AM"),
    ("AM-02", "Software inventory maintained", "AM"),
    ("AM-03", "Data classification applied", "AM"),
    ("RA-01", "Risk assessment performed regularly", "RA"),
    ("RA-02", "Threats and vulnerabilities identified", "RA"),
    ("RA-03", "Risk register maintained", "RA"),
    ("PR.AC-01", "Identities and credentials managed", "PR.AC"),
    ("PR.AC-02", "Remote access managed", "PR.AC"),
    ("PR.AC-03", "Least privilege enforced", "PR.AC"),
    ("PR.AC-04", "Access reviewed periodically", "PR.AC"),
    ("PR.AT-01", "Personnel trained in cybersecurity", "PR.AT"),
    ("PR.DS-01", "Data at rest protected", "PR.DS"),
    ("PR.DS-02", "Data in transit protected", "PR.DS"),
    ("PR.DS-03", "Backups maintained and tested", "PR.DS"),
    ("PR.IR-01", "Incident response plan maintained", "PR.IR"),
    ("DE.CM-01", "Networks monitored", "DE.CM"),
    ("DE.AE-01", "Anomalies analysed", "DE.AE"),
    ("RS.AN-01", "Incidents analysed and triaged", "RS.AN"),
    ("RS.MI-01", "Incidents contained and mitigated", "RS.MI"),
    ("RC.RP-01", "Recovery plan executed", "RC.RP"),
]

ISO_CONTROLS = [
    ("A.5.1", "Policies for information security", "A.5"),
    ("A.5.19", "Supplier relationships security policy", "A.5"),
    ("A.5.20", "Addressing security in supplier agreements", "A.5"),
    ("A.5.21", "Managing security in the ICT supply chain", "A.5"),
    ("A.5.22", "Supplier service monitoring and review", "A.5"),
    ("A.5.23", "Cloud services security", "A.5"),
    ("A.5.9", "Inventory of information assets", "A.5"),
    ("A.5.10", "Acceptable use of assets", "A.5"),
    ("A.5.12", "Classification of information", "A.5"),
    ("A.5.13", "Labelling of information", "A.5"),
    ("A.5.15", "Access control", "A.5"),
    ("A.5.16", "Identity management", "A.5"),
    ("A.5.17", "Authentication information", "A.5"),
    ("A.5.18", "Access rights", "A.5"),
    ("A.5.31", "Legal and contractual requirements", "A.5"),
    ("A.5.33", "Protection of records", "A.5"),
    ("A.5.34", "Privacy and protection of PII", "A.5"),
    ("A.5.35", "Independent review of information security", "A.5"),
    ("A.8.2", "Privileged access rights", "A.8"),
    ("A.8.3", "Information access restriction", "A.8"),
    ("A.8.5", "Secure authentication", "A.8"),
    ("A.8.9", "Configuration management", "A.8"),
    ("A.8.13", "Backup of information", "A.8"),
    ("A.8.15", "Logging", "A.8"),
    ("A.8.16", "Monitoring activities", "A.8"),
]

CONTROL_STATUSES = (["Implemented"] * 30 + ["Partial"] * 12 + ["Gap"] * 8)

POLICIES = [
    ("POL-001", "Information Security Policy", "3.0", "A. Rahman", "CISO", "Approved", "2026-01-15", "2027-01-15", "Overarching security policy for Acme Holdings."),
    ("POL-002", "Acceptable Use Policy", "2.1", "J. Kim", "CISO", "Approved", "2026-02-01", "2027-02-01", "Acceptable use of company systems and data."),
    ("POL-003", "Third-Party Risk Management Policy", "2.0", "A. Rahman", "CISO", "Approved", "2026-03-01", "2027-03-01", "Vendor onboarding, assessment and monitoring rules."),
    ("POL-004", "Data Classification Policy", "1.4", "D. Okafor", "CISO", "Approved", "2026-01-20", "2026-12-20", "Four-tier classification: Public/Internal/Confidential/Restricted."),
    ("POL-005", "Access Control Policy", "2.2", "J. Kim", "CISO", "Approved", "2026-02-10", "2027-02-10", "Least privilege, MFA, and periodic access reviews."),
    ("POL-006", "Incident Response Policy", "2.0", "J. Kim", "CISO", "Approved", "2026-04-01", "2027-04-01", "Incident classification, escalation and reporting."),
    ("POL-007", "Business Continuity Policy", "1.2", "T. Wright", "COO", "Approved", "2026-05-01", "2027-05-01", "BIA cadence, RTO/RPO targets, plan testing."),
    ("POL-008", "Backup and Recovery Policy", "1.5", "J. Kim", "CISO", "Approved", "2026-03-15", "2027-03-15", "Backup frequency, retention, restore testing."),
    ("POL-009", "Remote Working Policy", "1.1", "M. Patel", "CHRO", "Approved", "2026-06-01", "2027-06-01", "Secure remote access and device rules."),
    ("POL-010", "Data Protection and Privacy Policy", "2.3", "D. Okafor", "DPO", "Approved", "2026-01-25", "2027-01-25", "Handling of personal data and data subject rights."),
    ("POL-011", "Cloud Security Policy", "1.0", "J. Kim", "CISO", "Draft", "2026-11-01", "2027-05-01", "Cloud configuration and shared-responsibility rules (draft)."),
    ("POL-012", "AI Use Policy", "0.9", "A. Rahman", "CISO", "Draft", "2026-12-01", "2027-06-01", "Approved AI tools and data handling (draft)."),
]

BIA_FUNCTIONS = [
    ("BIA-001", "Order Processing & Fulfilment", "Operations", "T. Wright", "Tier 1 - Critical", 4, 1, 8, "ERP, WMS, payment gateway", "Tested"),
    ("BIA-002", "Financial Close & Reporting", "Finance", "D. Okafor", "Tier 1 - Critical", 4, 2, 8, "ERP, reporting DB, treasury system", "Tested"),
    ("BIA-003", "Manufacturing Production", "Manufacturing", "R. Gomez", "Tier 2 - Important", 24, 4, 48, "MES, SCADA historian, plant network", "Draft"),
    ("BIA-004", "Customer Support", "Sales", "S. Novak", "Tier 2 - Important", 8, 4, 24, "CRM, ticketing, email", "Tested"),
    ("BIA-005", "Payroll Processing", "HR", "M. Patel", "Tier 2 - Important", 24, 8, 48, "Payroll system, IdP, banking", "Draft"),
    ("BIA-006", "Marketing & Website", "Sales", "S. Novak", "Tier 3 - Normal", 72, 24, 120, "Website CMS, analytics", "Not started"),
]

CONTINUITY_RISKS = [
    ("CTR-001", "Data centre outage halts order processing", "BIA-001", "Loss of HQ data centre (power/fire)", 2, 5, "Failover to cloud DR site; quarterly test.", "Open"),
    ("CTR-002", "Cloud provider region failure", "BIA-002", "Primary cloud region unavailable", 2, 5, "Multi-region replication for ERP database.", "Open"),
    ("CTR-003", "Plant network outage stops production", "BIA-003", "Plant network segment failure", 3, 4, "Spare switches on site; manual run procedures.", "Open"),
    ("CTR-004", "CRM outage blocks customer support", "BIA-004", "CRM SaaS outage > 8h", 2, 3, "Offline ticket capture process; comms template.", "Open"),
    ("CTR-005", "Payroll system unavailable on pay day", "BIA-005", "Payroll SaaS outage", 1, 4, "Manual payroll runbook; emergency bank file.", "Open"),
]

REMEDIATION = [
    ("REM-001", "Enforce MFA on ManagedIT admin accounts", "Vendor Assessment", "VEN-003", "Critical", "J. Kim", "2026-12-31", "Open", None),
    ("REM-002", "Complete overdue privileged access review (ManagedIT)", "Vendor Assessment", "VEN-003", "High", "J. Kim", "2026-12-20", "Open", None),
    ("REM-003", "Patch internet-facing VPN gateway (CVE-2026-1001)", "Risk Register", "RSK-007", "High", "J. Kim", "2026-12-15", "Open", None),
    ("REM-004", "Fix cloud storage bucket permissions", "Risk Register", "RSK-017", "High", "J. Kim", "2026-12-20", "Open", None),
    ("REM-005", "Restrict BPO agent CRM roles to least privilege", "Vendor Assessment", "VEN-008", "High", "S. Novak", "2027-01-31", "Open", None),
    ("REM-006", "Amend ShipFast DPA with data retention clause", "Vendor Assessment", "VEN-005", "Medium", "T. Wright", "2027-01-15", "Open", None),
    ("REM-007", "Obtain updated sub-processor list from HR SaaS", "Vendor Assessment", "VEN-006", "Medium", "M. Patel", "2027-01-31", "Open", None),
    ("REM-008", "Test manufacturing continuity plan", "BIA", "BIA-003", "Medium", "R. Gomez", "2027-02-28", "Open", None),
    ("REM-009", "Approve Cloud Security Policy v1.0", "Policy Review", "POL-011", "Low", "A. Rahman", "2027-01-31", "Open", None),
    ("REM-010", "Rotate service account passwords (quarterly)", "Control Gap", "CTL-ISO-A.8.2", "Medium", "J. Kim", "2026-11-30", "Completed", "2026-11-28"),
]

EVENTS = [
    ("EVT-001", "2026-11-02 09:14:00", "Vendor Assessment", "ent:vendor", "VEN-003", "High", "ManagedIT privileged access review overdue 40 days"),
    ("EVT-002", "2026-11-18 11:02:00", "Vendor Onboarding", "ent:vendor", "VEN-007", "Low", "SecureDocs e-Sign onboarding approved"),
    ("EVT-003", "2026-11-25 15:40:00", "Control Monitoring", "ent:event", None, "Medium", "Control PR.AC-03 least privilege — partial implementation noted"),
    ("EVT-004", "2026-12-01 08:30:00", "Vendor Onboarding", "ent:vendor", "VEN-013", "Low", "ThreatIntel Feed Co onboarding approved"),
    ("EVT-005", "2026-12-03 10:05:00", "Risk Register", "ent:risk", None, "High", "Risk RSK-007 unpatched VPN gateway approaching due date"),
    ("EVT-006", "2026-12-05 14:22:00", "Access Review", "ent:vendor", "VEN-008", "Medium", "BPO agent access review removed 8 accounts"),
]


def seed():
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = init_db(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    conn.executemany(
        "INSERT INTO assets (asset_id, name, asset_type, business_unit, owner,"
        " data_classification, criticality, location, status)"
        " VALUES (?,?,?,?,?,?,?,?, 'Active')", ASSETS)

    conn.executemany(
        "INSERT INTO vendors (vendor_id, name, category, service, criticality,"
        " data_access, contact_email, contract_start, contract_end, status)"
        " VALUES (?,?,?,?,?,?,?,?,?, 'Active')", VENDORS)

    for v_id, a_type, date, assessor, pct, findings, rec, status in ASSESSMENTS:
        tier = vendor_risk_tier(pct)
        conn.execute(
            "INSERT INTO vendor_assessments (vendor_id, assessment_type,"
            " assessment_date, assessor, risk_score, risk_tier, findings,"
            " recommendation, status) VALUES (?,?,?,?,?,?,?,?,?)",
            (v_id, a_type, date, assessor, pct, tier, findings, rec, status))

    conn.executemany(
        "INSERT INTO questionnaires (vendor_id, questionnaire_name, sent_date,"
        " completed_date, score, max_score, status) VALUES (?,?,?,?,?,?,?)",
        QUESTIONNAIRES)

    conn.executemany(
        "INSERT INTO access_reviews (vendor_id, review_date, reviewer,"
        " accounts_reviewed, accounts_removed, accounts_retained, outcome)"
        " VALUES (?,?,?,?,?,?,?)", ACCESS_REVIEWS)

    for r_id, title, cat, unit, lh, imp, treat, owner, due, status, rl, ri in RISKS:
        score = risk_score(lh, imp)
        rscore = risk_score(rl, ri)
        conn.execute(
            "INSERT INTO risks (risk_id, title, category, business_unit,"
            " likelihood, impact, risk_score, risk_level, treatment, owner,"
            " due_date, status, residual_likelihood, residual_impact,"
            " residual_score) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (r_id, title, cat, unit, lh, imp, score, risk_level(score),
             treat, owner, due, status, rl, ri, rscore))

    controls = []
    for i, (ref, name, func) in enumerate(NIST_CONTROLS):
        controls.append((f"CTL-NIST-{ref}", name, "NIST CSF 2.0", ref,
                         f"NIST CSF 2.0 function/category {func}: {name}.",
                         CONTROL_STATUSES[i], "J. Kim", "2026-11-15"))
    for j, (ref, name, func) in enumerate(ISO_CONTROLS):
        controls.append((f"CTL-ISO-{ref}", name, "ISO 27001:2022", ref,
                         f"ISO/IEC 27001:2022 Annex A control {ref}: {name}.",
                         CONTROL_STATUSES[25 + j], "A. Rahman", "2026-11-15"))
    conn.executemany(
        "INSERT INTO controls (control_id, name, framework, framework_ref,"
        " description, status, owner, last_reviewed) VALUES (?,?,?,?,?,?,?,?)",
        controls)

    conn.executemany(
        "INSERT INTO policies (policy_id, title, version, owner, approver,"
        " status, effective_date, next_review_date, content_summary)"
        " VALUES (?,?,?,?,?,?,?,?,?)", POLICIES)

    conn.executemany(
        "INSERT INTO bia_functions (function_id, name, business_unit, owner,"
        " criticality_tier, rto_hours, rpo_hours,"
        " max_tolerable_downtime_hours, dependencies, continuity_plan_status)"
        " VALUES (?,?,?,?,?,?,?,?,?,?)", BIA_FUNCTIONS)

    for r_id, title, f_id, scenario, lh, imp, mitigation, status in CONTINUITY_RISKS:
        score = risk_score(lh, imp)
        conn.execute(
            "INSERT INTO continuity_risks (risk_id, title, function_id,"
            " scenario, likelihood, impact, risk_score, mitigation, status)"
            " VALUES (?,?,?,?,?,?,?,?,?)",
            (r_id, title, f_id, scenario, lh, imp, score, mitigation, status))

    conn.executemany(
        "INSERT INTO remediation (item_id, title, source, source_ref, severity,"
        " owner, due_date, status, completed_date) VALUES (?,?,?,?,?,?,?,?,?)",
        REMEDIATION)

    conn.executemany(
        "INSERT INTO security_events (event_id, event_time, source, sourcetype,"
        " vendor_id, severity, summary, splunk_status)"
        " VALUES (?,?,?,?,?,?,?, 'SIMULATED')", EVENTS)

    conn.commit()
    from src.database import table_counts
    counts = table_counts(conn)
    conn.close()
    print("Seeded:", counts)


if __name__ == "__main__":
    seed()
