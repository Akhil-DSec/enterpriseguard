"""SQLite schema and connection helpers for EnterpriseGuard."""

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS assets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    asset_type TEXT NOT NULL,
    business_unit TEXT NOT NULL,
    owner TEXT NOT NULL,
    data_classification TEXT NOT NULL,
    criticality TEXT NOT NULL,
    location TEXT,
    status TEXT NOT NULL DEFAULT 'Active'
);

CREATE TABLE IF NOT EXISTS vendors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vendor_id TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    service TEXT NOT NULL,
    criticality TEXT NOT NULL,
    data_access TEXT NOT NULL,
    contact_email TEXT,
    contract_start TEXT,
    contract_end TEXT,
    status TEXT NOT NULL DEFAULT 'Active'
);

CREATE TABLE IF NOT EXISTS vendor_assessments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vendor_id TEXT NOT NULL,
    assessment_type TEXT NOT NULL,
    assessment_date TEXT NOT NULL,
    assessor TEXT NOT NULL,
    risk_score REAL NOT NULL,
    risk_tier TEXT NOT NULL,
    findings TEXT,
    recommendation TEXT,
    status TEXT NOT NULL DEFAULT 'Completed'
);

CREATE TABLE IF NOT EXISTS questionnaires (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vendor_id TEXT NOT NULL,
    questionnaire_name TEXT NOT NULL,
    sent_date TEXT,
    completed_date TEXT,
    score REAL,
    max_score REAL,
    status TEXT NOT NULL DEFAULT 'Sent'
);

CREATE TABLE IF NOT EXISTS access_reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vendor_id TEXT NOT NULL,
    review_date TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    accounts_reviewed INTEGER NOT NULL,
    accounts_removed INTEGER NOT NULL DEFAULT 0,
    accounts_retained INTEGER NOT NULL DEFAULT 0,
    outcome TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS risks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    risk_id TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    business_unit TEXT NOT NULL,
    likelihood INTEGER NOT NULL,
    impact INTEGER NOT NULL,
    risk_score INTEGER NOT NULL,
    risk_level TEXT NOT NULL,
    treatment TEXT NOT NULL,
    owner TEXT NOT NULL,
    due_date TEXT,
    status TEXT NOT NULL DEFAULT 'Open',
    residual_likelihood INTEGER,
    residual_impact INTEGER,
    residual_score INTEGER
);

CREATE TABLE IF NOT EXISTS controls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    control_id TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    framework TEXT NOT NULL,
    framework_ref TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL,
    owner TEXT NOT NULL,
    last_reviewed TEXT
);

CREATE TABLE IF NOT EXISTS policies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    policy_id TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    version TEXT NOT NULL,
    owner TEXT NOT NULL,
    approver TEXT,
    status TEXT NOT NULL,
    effective_date TEXT,
    next_review_date TEXT,
    content_summary TEXT
);

CREATE TABLE IF NOT EXISTS bia_functions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    function_id TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    business_unit TEXT NOT NULL,
    owner TEXT NOT NULL,
    criticality_tier TEXT NOT NULL,
    rto_hours REAL NOT NULL,
    rpo_hours REAL NOT NULL,
    max_tolerable_downtime_hours REAL NOT NULL,
    dependencies TEXT,
    continuity_plan_status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS continuity_risks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    risk_id TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    function_id TEXT NOT NULL,
    scenario TEXT NOT NULL,
    likelihood INTEGER NOT NULL,
    impact INTEGER NOT NULL,
    risk_score INTEGER NOT NULL,
    mitigation TEXT,
    status TEXT NOT NULL DEFAULT 'Open'
);

CREATE TABLE IF NOT EXISTS remediation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    source TEXT NOT NULL,
    source_ref TEXT,
    severity TEXT NOT NULL,
    owner TEXT NOT NULL,
    due_date TEXT,
    status TEXT NOT NULL DEFAULT 'Open',
    completed_date TEXT
);

CREATE TABLE IF NOT EXISTS security_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id TEXT UNIQUE NOT NULL,
    event_time TEXT NOT NULL,
    source TEXT NOT NULL,
    sourcetype TEXT NOT NULL,
    vendor_id TEXT,
    severity TEXT NOT NULL,
    summary TEXT NOT NULL,
    splunk_status TEXT NOT NULL DEFAULT 'SIMULATED'
);
"""


def get_connection(db_path):
    """Return a SQLite connection with Row access."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path):
    """Create the schema if it does not exist. Returns the connection."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = get_connection(db_path)
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def table_counts(conn):
    """Return {table: row count} for the main tables."""
    tables = ["assets", "vendors", "risks", "controls", "policies",
              "bia_functions", "remediation", "vendor_assessments",
              "questionnaires", "access_reviews", "continuity_risks",
              "security_events"]
    return {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            for t in tables}
