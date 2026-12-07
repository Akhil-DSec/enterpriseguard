"""Security policy management and security control tracking."""

from src.models import overdue


def list_policies(conn, status=None):
    sql = "SELECT * FROM policies WHERE 1=1"
    params = []
    if status:
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY policy_id"
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def policies_due_review(conn, today):
    """Policies whose next_review_date has passed."""
    return [dict(r) for r in conn.execute(
        "SELECT * FROM policies WHERE next_review_date < ?"
        " AND status = 'Approved' ORDER BY next_review_date", (today,)
    ).fetchall()]


def list_controls(conn, framework=None, status=None):
    sql = "SELECT * FROM controls WHERE 1=1"
    params = []
    if framework:
        sql += " AND framework = ?"
        params.append(framework)
    if status:
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY control_id"
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def control_coverage(conn):
    """Return {framework: {status: count}} for readiness reporting."""
    rows = conn.execute(
        "SELECT framework, status, COUNT(*) c FROM controls GROUP BY 1, 2"
    ).fetchall()
    out = {}
    for r in rows:
        out.setdefault(r["framework"], {})[r["status"]] = r["c"]
    return out


def control_gaps(conn):
    """Controls not yet implemented (Gap or Partial)."""
    return [dict(r) for r in conn.execute(
        "SELECT * FROM controls WHERE status IN ('Gap', 'Partial')"
        " ORDER BY control_id").fetchall()]
