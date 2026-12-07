"""Third-party vendor inventory, onboarding, questionnaires, access reviews."""

from src.models import vendor_risk_tier, questionnaire_pct, onboarding_next_step


def list_vendors(conn, criticality=None):
    sql = "SELECT * FROM vendors WHERE 1=1"
    params = []
    if criticality:
        sql += " AND criticality = ?"
        params.append(criticality)
    sql += " ORDER BY vendor_id"
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def vendors_by_risk_tier(conn):
    """Current risk tier per vendor from its latest assessment."""
    out = {}
    for v in list_vendors(conn):
        row = conn.execute(
            "SELECT risk_tier FROM vendor_assessments WHERE vendor_id = ?"
            " ORDER BY assessment_date DESC LIMIT 1", (v["vendor_id"],)
        ).fetchone()
        tier = row["risk_tier"] if row else "Not assessed"
        out.setdefault(tier, []).append(v["vendor_id"])
    return out


def critical_vendors(conn):
    return list_vendors(conn, criticality="Critical")


def vendor_detail(conn, vendor_id):
    vendor = conn.execute(
        "SELECT * FROM vendors WHERE vendor_id = ?", (vendor_id,)).fetchone()
    if not vendor:
        return None
    assessments = [dict(r) for r in conn.execute(
        "SELECT * FROM vendor_assessments WHERE vendor_id = ?"
        " ORDER BY assessment_date DESC", (vendor_id,)).fetchall()]
    questionnaires = [dict(r) for r in conn.execute(
        "SELECT * FROM questionnaires WHERE vendor_id = ?"
        " ORDER BY sent_date DESC", (vendor_id,)).fetchall()]
    reviews = [dict(r) for r in conn.execute(
        "SELECT * FROM access_reviews WHERE vendor_id = ?"
        " ORDER BY review_date DESC", (vendor_id,)).fetchall()]
    return {"vendor": dict(vendor), "assessments": assessments,
            "questionnaires": questionnaires, "access_reviews": reviews}


def latest_assessment(conn, vendor_id):
    row = conn.execute(
        "SELECT * FROM vendor_assessments WHERE vendor_id = ?"
        " ORDER BY assessment_date DESC LIMIT 1", (vendor_id,)).fetchone()
    return dict(row) if row else None


def score_questionnaire(score, max_score):
    """Return (pct, tier) for a completed questionnaire."""
    pct = questionnaire_pct(score, max_score)
    return pct, vendor_risk_tier(pct)


def onboarding_status(conn, vendor_id):
    """Return the vendor's onboarding stage and next step.

    Onboarding assessments are stored as vendor_assessments with
    assessment_type 'Onboarding'.
    """
    row = conn.execute(
        "SELECT status FROM vendor_assessments WHERE vendor_id = ?"
        " AND assessment_type = 'Onboarding' ORDER BY assessment_date DESC"
        " LIMIT 1", (vendor_id,)).fetchone()
    if not row:
        return {"stage": "Intake", "next": onboarding_next_step("Intake")}
    stage = row["status"]
    if stage == "Onboarded":
        return {"stage": stage, "next": None}
    return {"stage": stage, "next": onboarding_next_step(stage)}


def overdue_access_reviews(conn, today, max_age_days=180):
    """Vendors whose latest access review is older than max_age_days
    (approximated by date comparison in SQL via julianday)."""
    rows = conn.execute(
        "SELECT v.vendor_id, v.name, MAX(a.review_date) last_review"
        " FROM vendors v LEFT JOIN access_reviews a ON a.vendor_id = v.vendor_id"
        " GROUP BY v.vendor_id HAVING last_review IS NULL"
        " OR julianday(?) - julianday(last_review) > ?",
        (today, max_age_days)).fetchall()
    return [dict(r) for r in rows]
