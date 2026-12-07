"""Executive and operational reports: console, Markdown, JSON, CSV.

All figures are read from the live SQLite database — no hard-coded numbers.
"""

import csv
import io
import json

from src import assets, bia, remediation, risk, vendors
from src.policies import control_coverage, list_controls, list_policies


def executive_summary(conn, today):
    """Return a dict summarising the security posture for executives."""
    counts = {}
    for t in ("assets", "vendors", "risks", "controls", "policies",
              "bia_functions", "remediation"):
        counts[t] = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    open_risks = risk.list_risks(conn, status="Open")
    rem = remediation.remediation_summary(conn, today)
    crit_vendors = vendors.critical_vendors(conn)
    high_tier = vendors.vendors_by_risk_tier(conn)
    gaps = len([c for c in list_controls(conn) if c["status"] in ("Gap", "Partial")])
    return {
        "date": today,
        "assets": counts["assets"],
        "vendors": counts["vendors"],
        "critical_vendors": len(crit_vendors),
        "vendors_by_risk_tier": {k: len(v) for k, v in high_tier.items()},
        "open_risks": len(open_risks),
        "risks_by_level": risk.risks_by_level(conn),
        "avg_open_risk_score": risk.average_risk_score(conn),
        "controls": counts["controls"],
        "control_gaps": gaps,
        "control_coverage": control_coverage(conn),
        "policies": counts["policies"],
        "policies_due_review": len([p for p in list_policies(conn)
                                     if p["next_review_date"] and
                                     p["next_review_date"] < today]),
        "bia_functions": counts["bia_functions"],
        "continuity_plans_not_tested": len(bia.plans_not_tested(conn)),
        "remediation": rem,
        "top_risks": [{"risk_id": r["risk_id"], "title": r["title"],
                       "risk_score": r["risk_score"],
                       "risk_level": r["risk_level"]}
                      for r in risk.top_risks(conn, 5)],
    }


def executive_summary_markdown(conn, today):
    s = executive_summary(conn, today)
    lines = [
        "# EnterpriseGuard — Executive Security Summary",
        "",
        f"Date: {s['date']}  |  Fictional company: Acme Holdings (synthetic data only)",
        "",
        "## Posture at a glance",
        "",
        f"- Assets in inventory: **{s['assets']}**",
        f"- Third-party vendors: **{s['vendors']}** ({s['critical_vendors']} critical)",
        f"- Vendors by latest risk tier: {s['vendors_by_risk_tier']}",
        f"- Open risks: **{s['open_risks']}** (average score {s['avg_open_risk_score']})",
        f"- Risks by level: {s['risks_by_level']}",
        f"- Controls tracked: **{s['controls']}** — {s['control_gaps']} with gaps/partial",
        f"- Policies: **{s['policies']}** ({s['policies_due_review']} due review)",
        f"- BIA functions: **{s['bia_functions']}**"
        f" ({s['continuity_plans_not_tested']} continuity plans not yet tested)",
        "",
        "## Remediation",
        "",
        f"- Total items: {s['remediation']['total']}, open: {s['remediation']['open']}, "
        f"completed: {s['remediation']['completed']} "
        f"({s['remediation']['completion_pct']}%), "
        f"overdue: {s['remediation']['overdue']}",
        f"- Open by severity: {s['remediation']['by_severity']}",
        "",
        "## Top 5 open risks",
        "",
    ]
    for r in s["top_risks"]:
        lines.append(f"- {r['risk_id']} — {r['title']} "
                     f"(score {r['risk_score']}, {r['risk_level']})")
    lines.append("")
    lines.append("> Synthetic lab data. Not an audit, certification, or "
                 "real vendor assessment.")
    return "\n".join(lines)


def vendor_risk_report(conn):
    """Per-vendor risk report rows (CSV-friendly dicts)."""
    rows = []
    for v in vendors.list_vendors(conn):
        a = vendors.latest_assessment(conn, v["vendor_id"])
        rows.append({
            "vendor_id": v["vendor_id"], "name": v["name"],
            "category": v["category"], "criticality": v["criticality"],
            "data_access": v["data_access"],
            "latest_assessment": a["assessment_type"] if a else "None",
            "latest_risk_score": a["risk_score"] if a else None,
            "latest_risk_tier": a["risk_tier"] if a else "Not assessed",
            "status": v["status"],
        })
    return rows


def vendor_risk_report_csv(conn):
    rows = vendor_risk_report(conn)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def bia_report_markdown(conn):
    lines = ["# Business Impact Analysis Report", "",
             "Fictional company: Acme Holdings (synthetic data only)", ""]
    for f in bia.list_functions(conn):
        lines.append(
            f"## {f['function_id']} — {f['name']} ({f['business_unit']})")
        lines.append(f"- Criticality: {f['criticality_tier']}")
        lines.append(f"- RTO: {f['rto_hours']}h | RPO: {f['rpo_hours']}h | "
                     f"MTD: {f['max_tolerable_downtime_hours']}h")
        lines.append(f"- Dependencies: {f['dependencies']}")
        lines.append(f"- Continuity plan: {f['continuity_plan_status']}")
        lines.append("")
    return "\n".join(lines)


def executive_summary_json(conn, today):
    return json.dumps(executive_summary(conn, today), indent=2)
