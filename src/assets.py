"""Business asset inventory and data classification queries."""

from src.models import CLASSIFICATION_ORDER


def list_assets(conn, business_unit=None, classification=None):
    sql = "SELECT * FROM assets WHERE 1=1"
    params = []
    if business_unit:
        sql += " AND business_unit = ?"
        params.append(business_unit)
    if classification:
        sql += " AND data_classification = ?"
        params.append(classification)
    sql += " ORDER BY asset_id"
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def assets_by_classification(conn):
    rows = conn.execute(
        "SELECT data_classification, COUNT(*) c FROM assets GROUP BY 1"
    ).fetchall()
    return {r["data_classification"]: r["c"] for r in rows}


def assets_by_unit(conn):
    rows = conn.execute(
        "SELECT business_unit, COUNT(*) c FROM assets GROUP BY 1 ORDER BY c DESC"
    ).fetchall()
    return {r["business_unit"]: r["c"] for r in rows}


def restricted_assets(conn):
    return [dict(r) for r in conn.execute(
        "SELECT * FROM assets WHERE data_classification = 'Restricted'"
        " ORDER BY asset_id").fetchall()]


def highest_classification(conn):
    """Return the most sensitive classification present in the inventory."""
    rows = conn.execute(
        "SELECT DISTINCT data_classification FROM assets").fetchall()
    present = [r["data_classification"] for r in rows]
    if not present:
        return None
    return max(present, key=lambda c: CLASSIFICATION_ORDER[c])
