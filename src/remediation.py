"""Remediation tracking."""

from src.models import overdue, severity_rank


def list_remediation(conn, status=None):
    sql = "SELECT * FROM remediation WHERE 1=1"
    params = []
    if status:
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY due_date"
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def open_items(conn):
    return list_remediation(conn, status="Open")


def overdue_items(conn, today):
    items = [r for r in open_items(conn)
             if overdue(r["due_date"], today, completed=False)]
    return sorted(items, key=lambda r: severity_rank(r["severity"]),
                  reverse=True)


def remediation_summary(conn, today):
    items = list_remediation(conn)
    open_ = [i for i in items if i["status"] == "Open"]
    done = [i for i in items if i["status"] == "Completed"]
    return {
        "total": len(items),
        "open": len(open_),
        "completed": len(done),
        "overdue": len(overdue_items(conn, today)),
        "completion_pct": round(len(done) / len(items) * 100, 1) if items else 0.0,
        "by_severity": {s: len([i for i in open_ if i["severity"] == s])
                        for s in ["Critical", "High", "Medium", "Low"]},
    }
