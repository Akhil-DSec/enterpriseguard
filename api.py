"""FastAPI read-only API for EnterpriseGuard.

Run: uvicorn api:app --reload --port 8001
Endpoints are read-only; no writes, no authentication in this lab build
(authentication is documented as a future improvement).
"""

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException

from src import assets, bia, remediation, risk, vendors
from src.database import get_connection, init_db
from src.policies import list_controls, list_policies
from src.reports import executive_summary
from src.splunk_hec import SplunkHECClient

DB_PATH = Path(__file__).resolve().parent / "data" / "enterpriseguard.db"
TODAY = os.environ.get("EG_TODAY", "2026-12-07")

app = FastAPI(title="EnterpriseGuard API",
              description="Read-only API for the EnterpriseGuard lab. "
                          "Synthetic data only.",
              version="1.0.0")
_hec = SplunkHECClient()


def _conn():
    init_db(DB_PATH)
    return get_connection(DB_PATH)


@app.get("/health")
def health():
    return {"status": "ok", "splunk": _hec.get_status()}


@app.get("/dashboard")
def dashboard():
    conn = _conn()
    try:
        return executive_summary(conn, TODAY)
    finally:
        conn.close()


@app.get("/assets")
def get_assets(classification: str | None = None):
    conn = _conn()
    try:
        return assets.list_assets(conn, classification=classification)
    finally:
        conn.close()


@app.get("/vendors")
def get_vendors(criticality: str | None = None):
    conn = _conn()
    try:
        return vendors.list_vendors(conn, criticality=criticality)
    finally:
        conn.close()


@app.get("/vendors/{vendor_id}")
def get_vendor(vendor_id: str):
    conn = _conn()
    try:
        detail = vendors.vendor_detail(conn, vendor_id)
        if not detail:
            raise HTTPException(status_code=404, detail="vendor not found")
        return detail
    finally:
        conn.close()


@app.get("/risks")
def get_risks(status: str | None = None):
    conn = _conn()
    try:
        return risk.list_risks(conn, status=status)
    finally:
        conn.close()


@app.get("/controls")
def get_controls(framework: str | None = None):
    conn = _conn()
    try:
        return list_controls(conn, framework=framework)
    finally:
        conn.close()


@app.get("/policies")
def get_policies():
    conn = _conn()
    try:
        return list_policies(conn)
    finally:
        conn.close()


@app.get("/bia")
def get_bia():
    conn = _conn()
    try:
        return bia.list_functions(conn)
    finally:
        conn.close()


@app.get("/remediation")
def get_remediation(status: str | None = None):
    conn = _conn()
    try:
        return remediation.list_remediation(conn, status=status)
    finally:
        conn.close()
