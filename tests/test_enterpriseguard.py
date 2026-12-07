"""EnterpriseGuard tests — pytest. Run: python -m pytest tests/ -v"""

import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import assets, bia, remediation, risk, vendors  # noqa: E402
from src.database import get_connection, init_db, table_counts  # noqa: E402
from src.models import (bia_tier_for_rto, bia_valid, classify_data,  # noqa: E402
                        onboarding_next_step, overdue, questionnaire_pct,
                        residual_score, risk_level, risk_score,
                        severity_rank, vendor_risk_tier)
from src.policies import (control_coverage, control_gaps, list_controls,  # noqa: E402
                          list_policies, policies_due_review)
from src.reports import (executive_summary, executive_summary_markdown,  # noqa: E402
                         vendor_risk_report, vendor_risk_report_csv)
from src.splunk_hec import SplunkHECClient  # noqa: E402

TODAY = "2026-12-07"


@pytest.fixture()
def conn(tmp_path):
    db = tmp_path / "test.db"
    c = init_db(db)
    yield c
    c.close()


@pytest.fixture()
def seeded(tmp_path):
    """Seeded DB via the real seed script (in-memory copy of its logic)."""
    import scripts.seed_data as seed
    seed.DB_PATH = tmp_path / "seed.db"
    seed.seed()
    c = get_connection(seed.DB_PATH)
    yield c
    c.close()


# ---- models: risk scoring ----
def test_risk_score_bounds():
    assert risk_score(1, 1) == 1
    assert risk_score(5, 5) == 25
    assert risk_score(3, 4) == 12


def test_risk_score_invalid():
    with pytest.raises(ValueError):
        risk_score(0, 3)
    with pytest.raises(ValueError):
        risk_score(3, 6)
    with pytest.raises(TypeError):
        risk_score(3.5, 3)


def test_risk_level_boundaries():
    assert risk_level(1) == "Low"
    assert risk_level(5) == "Low"
    assert risk_level(6) == "Medium"
    assert risk_level(11) == "Medium"
    assert risk_level(12) == "High"
    assert risk_level(19) == "High"
    assert risk_level(20) == "Critical"
    assert risk_level(25) == "Critical"


def test_risk_level_invalid():
    with pytest.raises(ValueError):
        risk_level(0)
    with pytest.raises(ValueError):
        risk_level(26)


def test_residual_score():
    assert residual_score(20, 0.5) == 10
    assert residual_score(25, 0.0) == 25
    assert residual_score(25, 0.9) in (2, 3)  # 25*0.1 = 2.5 -> round 2
    assert residual_score(1, 0.9) == 1  # clamped to >= 1
    with pytest.raises(ValueError):
        residual_score(10, 1.0)


# ---- models: vendor risk ----
def test_vendor_risk_tier_boundaries():
    assert vendor_risk_tier(0) == "Low"
    assert vendor_risk_tier(24) == "Low"
    assert vendor_risk_tier(25) == "Medium"
    assert vendor_risk_tier(49) == "Medium"
    assert vendor_risk_tier(50) == "High"
    assert vendor_risk_tier(69) == "High"
    assert vendor_risk_tier(70) == "Critical"
    assert vendor_risk_tier(100) == "Critical"
    with pytest.raises(ValueError):
        vendor_risk_tier(101)


def test_questionnaire_pct():
    assert questionnaire_pct(25, 50) == 50.0
    assert questionnaire_pct(0, 50) == 0.0
    assert questionnaire_pct(50, 50) == 100.0
    with pytest.raises(ValueError):
        questionnaire_pct(5, 0)
    with pytest.raises(ValueError):
        questionnaire_pct(51, 50)


def test_score_questionnaire():
    pct, tier = vendors.score_questionnaire(27, 50)
    assert pct == 54.0 and tier == "High"
    pct, tier = vendors.score_questionnaire(9, 50)
    assert pct == 18.0 and tier == "Low"


# ---- models: classification ----
def test_classify_data():
    assert classify_data("Database", True, False, False) == "Confidential"
    assert classify_data("Database", False, True, False) == "Confidential"
    assert classify_data("Database", False, False, True) == "Restricted"
    assert classify_data("Server", False, False, False) == "Internal"
    assert classify_data("Website", False, False, False) == "Public"


def test_bia_tier_for_rto():
    assert bia_tier_for_rto(4) == "Tier 1 - Critical"
    assert bia_tier_for_rto(5) == "Tier 2 - Important"
    assert bia_tier_for_rto(24) == "Tier 2 - Important"
    assert bia_tier_for_rto(72) == "Tier 3 - Normal"
    assert bia_tier_for_rto(200) == "Tier 4 - Low"
    with pytest.raises(ValueError):
        bia_tier_for_rto(-1)


def test_bia_valid():
    assert bia_valid(4, 1, 8) is True
    assert bia_valid(4, 8, 8) is False   # RPO > RTO
    assert bia_valid(10, 2, 8) is False  # RTO > MTD
    assert bia_valid(4, 4, 4) is True   # boundary: equal is valid
    assert bia_valid(-1, 1, 8) is False


def test_overdue():
    assert overdue("2026-12-01", TODAY) is True
    assert overdue("2026-12-07", TODAY) is False  # due today, not overdue
    assert overdue("2027-01-01", TODAY) is False
    assert overdue("2026-12-01", TODAY, completed=True) is False
    assert overdue(None, TODAY) is False


def test_severity_rank():
    assert severity_rank("Critical") > severity_rank("High") > \
        severity_rank("Medium") > severity_rank("Low")
    assert severity_rank("Unknown") == 0


def test_onboarding_flow():
    assert onboarding_next_step("Intake") == "Questionnaire Sent"
    assert onboarding_next_step("Risk Assessment") == "Security Review"
    assert onboarding_next_step("Approved") == "Onboarded"
    assert onboarding_next_step("Onboarded") is None
    with pytest.raises(ValueError):
        onboarding_next_step("Bogus")


# ---- database / seed ----
def test_schema_tables(conn):
    counts = table_counts(conn)
    assert set(counts) >= {"assets", "vendors", "risks", "controls",
                           "policies", "bia_functions", "remediation"}
    assert all(v == 0 for v in counts.values())


def test_seed_counts(seeded):
    counts = table_counts(seeded)
    assert counts["assets"] == 40
    assert counts["vendors"] == 15
    assert counts["risks"] == 20
    assert counts["controls"] == 50
    assert counts["policies"] == 12
    assert counts["bia_functions"] == 6
    assert counts["remediation"] == 10
    assert counts["vendor_assessments"] == 15
    assert counts["questionnaires"] == 10
    assert counts["access_reviews"] == 8
    assert counts["continuity_risks"] == 5
    assert counts["security_events"] == 6


def test_seed_risk_scores_consistent(seeded):
    for r in seeded.execute("SELECT * FROM risks").fetchall():
        assert r["risk_score"] == r["likelihood"] * r["impact"]
        assert r["risk_level"] == risk_level(r["risk_score"])
        assert r["residual_score"] == r["residual_likelihood"] * \
            r["residual_impact"]


def test_seed_control_statuses(seeded):
    statuses = [r["status"] for r in seeded.execute(
        "SELECT status FROM controls").fetchall()]
    assert statuses.count("Implemented") == 30
    assert statuses.count("Partial") == 12
    assert statuses.count("Gap") == 8


# ---- assets ----
def test_assets_by_classification(seeded):
    by_cls = assets.assets_by_classification(seeded)
    assert sum(by_cls.values()) == 40
    assert set(by_cls) <= {"Public", "Internal", "Confidential", "Restricted"}
    assert by_cls["Restricted"] == 9


def test_restricted_assets(seeded):
    restricted = assets.restricted_assets(seeded)
    assert len(restricted) == 9
    assert all(a["data_classification"] == "Restricted" for a in restricted)


def test_highest_classification(seeded):
    assert assets.highest_classification(seeded) == "Restricted"


def test_assets_by_unit(seeded):
    by_unit = assets.assets_by_unit(seeded)
    assert sum(by_unit.values()) == 40
    assert by_unit["IT"] == 11


# ---- vendors ----
def test_critical_vendors(seeded):
    crit = vendors.critical_vendors(seeded)
    assert len(crit) == 3
    assert {v["vendor_id"] for v in crit} == {"VEN-001", "VEN-002", "VEN-003"}


def test_vendors_by_risk_tier(seeded):
    tiers = vendors.vendors_by_risk_tier(seeded)
    assert "VEN-003" in tiers.get("High", [])
    assert "VEN-001" in tiers.get("Low", [])
    assert "Critical" not in tiers  # no vendor scores >= 70 in seeded data
    assert sum(len(v) for v in tiers.values()) == 15


def test_vendor_detail(seeded):
    d = vendors.vendor_detail(seeded, "VEN-003")
    assert d["vendor"]["name"] == "ManagedIT Partners"
    assert len(d["assessments"]) == 1
    assert d["assessments"][0]["risk_tier"] == "High"
    assert len(d["questionnaires"]) == 1
    assert len(d["access_reviews"]) == 1
    assert vendors.vendor_detail(seeded, "VEN-999") is None


def test_latest_assessment(seeded):
    a = vendors.latest_assessment(seeded, "VEN-001")
    assert a["risk_score"] == 18 and a["risk_tier"] == "Low"
    assert vendors.latest_assessment(seeded, "VEN-999") is None


def test_onboarding_status(seeded):
    # VEN-007 has an Onboarding assessment with status Approved
    s = vendors.onboarding_status(seeded, "VEN-007")
    assert s["stage"] == "Approved" and s["next"] == "Onboarded"
    # VEN-001 has no onboarding assessment -> Intake
    s = vendors.onboarding_status(seeded, "VEN-001")
    assert s["stage"] == "Intake" and s["next"] == "Questionnaire Sent"


def test_overdue_access_reviews(seeded):
    overdue_reviews = vendors.overdue_access_reviews(seeded, TODAY)
    ids = {r["vendor_id"] for r in overdue_reviews}
    # VEN-005 last review 2026-06-12 -> 178 days before 2026-12-07... check
    # 2026-06-12 to 2026-12-07 = 178 days, under 180 -> not overdue
    assert "VEN-005" not in ids
    # Vendors with no review at all are overdue
    assert "VEN-007" in ids and "VEN-009" in ids


# ---- risks ----
def test_risks_by_level(seeded):
    by_level = risk.risks_by_level(seeded)
    assert sum(by_level.values()) == 20
    assert by_level == {"High": 6, "Medium": 12, "Low": 2}


def test_top_risks_sorted(seeded):
    top = risk.top_risks(seeded, 5)
    scores = [r["risk_score"] for r in top]
    assert scores == sorted(scores, reverse=True)
    assert len(top) == 5


def test_average_risk_score(seeded):
    avg = risk.average_risk_score(seeded)
    assert 1 <= avg <= 25


def test_compute_risk():
    out = risk.compute_risk(4, 4, 0.5)
    assert out["inherent_score"] == 16 and out["inherent_level"] == "High"
    assert out["residual_score"] == 8 and out["residual_level"] == "Medium"


# ---- BIA ----
def test_bia_functions(seeded):
    fns = bia.list_functions(seeded)
    assert len(fns) == 6
    assert fns[0]["rto_hours"] == 4  # sorted by RTO ascending
    tiers = bia.functions_by_tier(seeded)
    assert tiers["Tier 1 - Critical"] == 2


def test_bia_validate_function(seeded):
    for f in bia.list_functions(seeded):
        valid, tier = bia.validate_function(
            f["rto_hours"], f["rpo_hours"],
            f["max_tolerable_downtime_hours"])
        assert valid is True
        assert tier == f["criticality_tier"]


def test_plans_not_tested(seeded):
    untested = bia.plans_not_tested(seeded)
    assert len(untested) == 3
    assert all(p["continuity_plan_status"] != "Tested" for p in untested)


def test_continuity_risks(seeded):
    cr = bia.continuity_risks(seeded)
    assert len(cr) == 5
    assert all(r["risk_score"] == r["likelihood"] * r["impact"] for r in cr)


# ---- policies & controls ----
def test_policies_due_review(seeded):
    due = policies_due_review(seeded, TODAY)
    # POL-004 next review 2026-12-20 is in the future; none due before today
    assert due == []
    due_later = policies_due_review(seeded, "2027-01-01")
    assert len(due_later) >= 1


def test_control_coverage(seeded):
    cov = control_coverage(seeded)
    assert cov["NIST CSF 2.0"]["Implemented"] == 25
    assert cov["ISO 27001:2022"]["Gap"] == 8
    total = sum(sum(v.values()) for v in cov.values())
    assert total == 50


def test_control_gaps(seeded):
    gaps = control_gaps(seeded)
    assert len(gaps) == 20  # 12 Partial + 8 Gap
    assert all(c["status"] in ("Gap", "Partial") for c in gaps)


def test_list_controls_filter(seeded):
    nist = list_controls(seeded, framework="NIST CSF 2.0")
    assert len(nist) == 25
    iso = list_controls(seeded, framework="ISO 27001:2022")
    assert len(iso) == 25
    impl = list_controls(seeded, status="Implemented")
    assert len(impl) == 30


# ---- remediation ----
def test_remediation_summary(seeded):
    s = remediation.remediation_summary(seeded, TODAY)
    assert s["total"] == 10
    assert s["open"] == 9
    assert s["completed"] == 1
    assert s["completion_pct"] == 10.0
    assert s["by_severity"]["Critical"] == 1


def test_overdue_items_sorted(seeded):
    items = remediation.overdue_items(seeded, TODAY)
    # Due 2026-12-15 and 2026-12-20 are overdue on 2026-12-07? No — future.
    # Only items due before 2026-12-07 and open: none (REM-010 completed).
    assert items == []
    items_later = remediation.overdue_items(seeded, "2027-01-01")
    assert len(items_later) >= 3
    # Highest severity first
    assert items_later[0]["severity"] == "Critical"


# ---- reports ----
def test_executive_summary(seeded):
    s = executive_summary(seeded, TODAY)
    assert s["assets"] == 40
    assert s["vendors"] == 15
    assert s["critical_vendors"] == 3
    assert s["open_risks"] == 20
    assert s["controls"] == 50
    assert s["control_gaps"] == 20
    assert s["policies"] == 12
    assert s["bia_functions"] == 6
    assert len(s["top_risks"]) == 5


def test_executive_summary_markdown(seeded):
    md = executive_summary_markdown(seeded, TODAY)
    assert "# EnterpriseGuard" in md
    assert "Acme Holdings" in md
    assert "Synthetic" in md


def test_vendor_risk_report_csv(seeded):
    csv_text = vendor_risk_report_csv(seeded)
    lines = csv_text.strip().splitlines()
    assert len(lines) == 16  # header + 15 vendors
    assert "VEN-001" in csv_text
    rows = vendor_risk_report(seeded)
    assert len(rows) == 15


# ---- Splunk HEC client ----
def test_hec_default_simulated():
    client = SplunkHECClient()
    assert client.mode == "SIMULATED"
    assert client.get_status()["token_configured"] is False


def test_hec_send_simulated_no_network():
    client = SplunkHECClient()
    ok, msg = client.send_vendor_incident("VEN-003", "High", "test")
    assert ok is False
    assert "simulated" in msg


def test_hec_test_connection_no_server():
    client = SplunkHECClient(token="dummy-token")
    ok, msg = client.test_connection()
    assert ok is False
    assert client.mode == "SIMULATED"  # stays simulated on failure


def test_hec_send_control_failure_simulated():
    client = SplunkHECClient()
    ok, msg = client.send_control_failure("CTL-NIST-PR.AC-03", "PR.AC",
                                          "test")
    assert ok is False
