"""Risk register queries and summaries."""

from src.models import risk_level, risk_score


def list_risks(conn, status=None, level=None):
    sql = "SELECT * FROM risks WHERE 1=1"
    params = []
    if status:
        sql += " AND status = ?"
        params.append(status)
    if level:
        sql += " AND risk_level = ?"
        params.append(level)
    sql += " ORDER BY risk_score DESC, risk_id"
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def risks_by_level(conn):
    rows = conn.execute(
        "SELECT risk_level, COUNT(*) c FROM risks GROUP BY 1").fetchall()
    return {r["risk_level"]: r["c"] for r in rows}


def risks_by_category(conn):
    rows = conn.execute(
        "SELECT category, COUNT(*) c FROM risks GROUP BY 1 ORDER BY c DESC"
    ).fetchall()
    return {r["category"]: r["c"] for r in rows}


def top_risks(conn, n=5):
    return list_risks(conn, status="Open")[:n]


def average_risk_score(conn):
    row = conn.execute(
        "SELECT AVG(risk_score) avg FROM risks WHERE status = 'Open'"
    ).fetchone()
    return round(row["avg"], 2) if row["avg"] is not None else 0.0


def compute_risk(likelihood, impact, treatment_effectiveness=0.0):
    """Return dict with inherent score/level and residual score/level."""
    inherent = risk_score(likelihood, impact)
    from src.models import residual_score
    residual = residual_score(inherent, treatment_effectiveness)
    return {"inherent_score": inherent, "inherent_level": risk_level(inherent),
            "residual_score": residual, "residual_level": risk_level(residual)}
