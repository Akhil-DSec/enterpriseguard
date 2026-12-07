"""Business impact analysis (BIA) and business continuity risk."""

from src.models import bia_tier_for_rto, bia_valid


def list_functions(conn):
    return [dict(r) for r in conn.execute(
        "SELECT * FROM bia_functions ORDER BY rto_hours, function_id"
    ).fetchall()]


def functions_by_tier(conn):
    rows = conn.execute(
        "SELECT criticality_tier, COUNT(*) c FROM bia_functions GROUP BY 1"
    ).fetchall()
    return {r["criticality_tier"]: r["c"] for r in rows}


def validate_function(rto_hours, rpo_hours, mtd_hours):
    """Return (is_valid, expected_tier)."""
    return bia_valid(rto_hours, rpo_hours, mtd_hours), \
        bia_tier_for_rto(rto_hours)


def continuity_risks(conn, function_id=None):
    sql = "SELECT * FROM continuity_risks WHERE 1=1"
    params = []
    if function_id:
        sql += " AND function_id = ?"
        params.append(function_id)
    sql += " ORDER BY risk_score DESC"
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def plans_not_tested(conn):
    return [dict(r) for r in conn.execute(
        "SELECT * FROM bia_functions WHERE continuity_plan_status != 'Tested'"
        " ORDER BY rto_hours").fetchall()]
