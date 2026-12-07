"""EnterpriseGuard — Streamlit executive dashboard.

Synthetic data only (fictional Acme Holdings). No real vendor assessment,
audit result, or certification is claimed.
"""

import os
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src import assets, bia, remediation, risk, vendors  # noqa: E402
from src.database import get_connection, init_db  # noqa: E402
from src.policies import control_coverage, list_controls, list_policies  # noqa: E402
from src.reports import (bia_report_markdown, executive_summary,  # noqa: E402
                         executive_summary_markdown, vendor_risk_report)
from src.splunk_hec import SplunkHECClient  # noqa: E402

BASE = Path(__file__).resolve().parent
DB_PATH = BASE / "data" / "enterpriseguard.db"
TODAY = os.environ.get("EG_TODAY", "2026-12-07")

st.set_page_config(page_title="EnterpriseGuard", layout="wide",
                   page_icon="🛡️")
st.title("🛡️ EnterpriseGuard — Business Security & Third-Party Risk")
st.caption("Fictional company: Acme Holdings. Synthetic data only — "
           "not an audit, certification, or real vendor assessment.")

init_db(DB_PATH)
conn = get_connection(DB_PATH)
hec = SplunkHECClient()

page = st.sidebar.selectbox(
    "Navigate",
    ["Executive Dashboard", "Asset Inventory", "Vendors & Third-Party Risk",
     "Risk Register", "Controls", "Policies", "Business Impact Analysis",
     "Remediation", "Executive Reports", "Splunk Integration"])

if page == "Executive Dashboard":
    s = executive_summary(conn, TODAY)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Assets", s["assets"])
    c2.metric("Vendors", s["vendors"], f"{s['critical_vendors']} critical")
    c3.metric("Open Risks", s["open_risks"],
              f"avg score {s['avg_open_risk_score']}")
    c4.metric("Control Gaps", s["control_gaps"], f"of {s['controls']} controls")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Policies", s["policies"], f"{s['policies_due_review']} due review")
    c2.metric("BIA Functions", s["bia_functions"],
              f"{s['continuity_plans_not_tested']} plans untested")
    c3.metric("Remediation Open", s["remediation"]["open"],
              f"{s['remediation']['overdue']} overdue")
    c4.metric("Remediation Complete", f"{s['remediation']['completion_pct']}%")

    st.subheader("Risks by level")
    st.plotly_chart(px.bar(x=list(s["risks_by_level"].keys()),
                           y=list(s["risks_by_level"].values()),
                           labels={"x": "Level", "y": "Count"},
                           title="Open risks by level"), use_container_width=True)
    st.subheader("Top 5 open risks")
    st.dataframe(pd.DataFrame(s["top_risks"]), use_container_width=True)
    st.subheader("Vendors by latest risk tier")
    st.dataframe(pd.DataFrame(
        [{"tier": k, "vendors": v} for k, v in
         s["vendors_by_risk_tier"].items()]), use_container_width=True)

elif page == "Asset Inventory":
    st.subheader("Business Asset Inventory")
    cls = st.selectbox("Data classification",
                       ["All"] + ["Public", "Internal", "Confidential",
                                  "Restricted"])
    df = pd.DataFrame(assets.list_assets(
        conn, classification=None if cls == "All" else cls))
    st.dataframe(df, use_container_width=True)
    st.subheader("Assets by classification")
    st.plotly_chart(px.pie(values=list(assets.assets_by_classification(conn).values()),
                           names=list(assets.assets_by_classification(conn).keys()),
                           title="Assets by data classification"),
                    use_container_width=True)
    st.subheader("Assets by business unit")
    st.dataframe(pd.DataFrame(list(assets.assets_by_unit(conn).items()),
                              columns=["Business unit", "Assets"]),
                 use_container_width=True)

elif page == "Vendors & Third-Party Risk":
    st.subheader("Third-Party Vendor Inventory")
    df = pd.DataFrame(vendor_risk_report(conn))
    st.dataframe(df, use_container_width=True)
    st.subheader("Critical vendors")
    st.dataframe(pd.DataFrame(vendors.critical_vendors(conn)),
                 use_container_width=True)
    st.subheader("Vendor detail")
    v_id = st.selectbox("Vendor", [v["vendor_id"] for v in
                                   vendors.list_vendors(conn)])
    detail = vendors.vendor_detail(conn, v_id)
    st.json(detail)
    st.subheader("Access reviews overdue (>180 days)")
    st.dataframe(pd.DataFrame(vendors.overdue_access_reviews(conn, TODAY)),
                 use_container_width=True)

elif page == "Risk Register":
    st.subheader("Risk Register")
    st.dataframe(pd.DataFrame(risk.list_risks(conn)), use_container_width=True)
    st.subheader("Risks by category")
    st.plotly_chart(px.bar(x=list(risk.risks_by_category(conn).keys()),
                           y=list(risk.risks_by_category(conn).values()),
                           labels={"x": "Category", "y": "Count"},
                           title="Risks by category"), use_container_width=True)

elif page == "Controls":
    st.subheader("Security Control Tracking")
    fw = st.selectbox("Framework", ["All", "NIST CSF 2.0", "ISO 27001:2022"])
    st.dataframe(pd.DataFrame(list_controls(
        conn, framework=None if fw == "All" else fw)), use_container_width=True)
    st.subheader("Control coverage by framework")
    st.json(control_coverage(conn))
    st.caption("Readiness/gap tracking only — not certification or an "
               "independent examination.")

elif page == "Policies":
    st.subheader("Security Policy Management")
    st.dataframe(pd.DataFrame(list_policies(conn)), use_container_width=True)
    st.subheader("Policies due review")
    from src.policies import policies_due_review
    st.dataframe(pd.DataFrame(policies_due_review(conn, TODAY)),
                 use_container_width=True)

elif page == "Business Impact Analysis":
    st.subheader("Business Impact Analysis")
    st.dataframe(pd.DataFrame(bia.list_functions(conn)), use_container_width=True)
    st.subheader("Continuity risks")
    st.dataframe(pd.DataFrame(bia.continuity_risks(conn)),
                 use_container_width=True)
    st.subheader("Continuity plans not yet tested")
    st.dataframe(pd.DataFrame(bia.plans_not_tested(conn)),
                 use_container_width=True)

elif page == "Remediation":
    st.subheader("Remediation Tracking")
    st.json(remediation.remediation_summary(conn, TODAY))
    st.dataframe(pd.DataFrame(remediation.list_remediation(conn)),
                 use_container_width=True)
    st.subheader("Overdue items (highest severity first)")
    st.dataframe(pd.DataFrame(remediation.overdue_items(conn, TODAY)),
                 use_container_width=True)

elif page == "Executive Reports":
    st.subheader("Executive Reports")
    st.markdown(executive_summary_markdown(conn, TODAY))
    st.subheader("Business Impact Analysis report")
    st.markdown(bia_report_markdown(conn))
    st.download_button("Download executive summary (Markdown)",
                       executive_summary_markdown(conn, TODAY),
                       file_name="executive_summary.md")
    st.download_button("Download vendor risk report (CSV)",
                       pd.DataFrame(vendor_risk_report(conn)).to_csv(index=False),
                       file_name="vendor_risk_report.csv")

elif page == "Splunk Integration":
    st.subheader("Splunk Integration")
    st.json(hec.get_status())
    st.caption("Default mode is SIMULATED. Mode becomes REAL only after a "
               "successful connection test in this session. No Splunk "
               "instance is installed in this lab environment.")
    if st.button("Test Splunk connection"):
        ok, msg = hec.test_connection()
        st.write(f"Result: {ok} — {msg}")
        st.json(hec.get_status())
    if st.button("Send test vendor incident event"):
        ok, msg = hec.send_vendor_incident("VEN-003", "High",
                                           "Test vendor incident event")
        st.write(f"Result: {ok} — {msg}")
    st.subheader("Security events (local log)")
    events = [dict(r) for r in conn.execute(
        "SELECT * FROM security_events ORDER BY event_time DESC").fetchall()]
    st.dataframe(pd.DataFrame(events), use_container_width=True)
    st.markdown("SPL queries, dashboard XML and alerts live in `spl/` — "
                "see `spl/README.md` for ingestion and field extraction docs.")
