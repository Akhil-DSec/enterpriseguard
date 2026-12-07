"""Generate architecture diagram + charts from the real seeded database.

Run: python scripts/make_diagrams.py
Outputs: docs/architecture.png, docs/screenshots/*.png
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import assets, remediation, risk, vendors  # noqa: E402
from src.database import get_connection, init_db  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
DB_PATH = BASE / "data" / "enterpriseguard.db"
TODAY = "2026-12-07"


def architecture():
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("EnterpriseGuard — Architecture (lab, synthetic data)",
                 fontsize=14, weight="bold")

    def box(x, y, w, h, title, lines, color="#dceefb"):
        ax.add_patch(FancyBboxPatch((x, y), w, h,
                                    boxstyle="round,pad=0.08",
                                    fc=color, ec="#2b6cb0"))
        ax.text(x + w / 2, y + h - 0.35, title, ha="center",
                va="top", weight="bold", fontsize=10)
        ax.text(x + w / 2, y + h - 0.85, "\n".join(lines), ha="center",
                va="top", fontsize=8.5)

    box(0.3, 4.6, 3.4, 2.0, "Streamlit Dashboard", ["Executive KPIs", "Assets / Vendors / Risks", "BIA / Remediation / Reports"], "#e6f4ea")
    box(4.3, 4.6, 3.4, 2.0, "FastAPI (read-only)", ["GET /dashboard", "GET /vendors, /risks", "GET /assets, /controls"], "#fef3c7")
    box(8.3, 4.6, 3.4, 2.0, "Splunk HEC client", ["SIMULATED default", "REAL after test", "ent:vendor / ent:event"], "#fde8e8")
    box(3.3, 1.6, 5.4, 2.2, "Python service layer (src/)", ["assets, vendors, risk, bia", "policies, controls, remediation", "reports, models, database"], "#dceefb")
    box(3.3, 0.2, 5.4, 1.0, "SQLite — enterpriseguard.db", ["12 tables: assets, vendors, risks, controls,", "policies, BIA, remediation, events"], "#e8e8e8")
    for (x1, y1, x2, y2) in [(2.0, 4.6, 4.5, 3.8), (6.0, 4.6, 6.0, 3.8),
                            (10.0, 4.6, 7.5, 3.8), (6.0, 1.6, 6.0, 1.2)]:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    fig.tight_layout()
    fig.savefig(BASE / "docs" / "architecture.png", dpi=150)
    plt.close(fig)


def charts(conn):
    out = BASE / "docs" / "screenshots"
    out.mkdir(parents=True, exist_ok=True)

    # 1. Risks by level
    levels = risk.risks_by_level(conn)
    order = ["Critical", "High", "Medium", "Low"]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar([l for l in order if l in levels],
           [levels[l] for l in order if l in levels], color="#2b6cb0")
    ax.set_title("Open risks by level (seeded data, 20 risks)")
    ax.set_ylabel("Count")
    fig.tight_layout()
    fig.savefig(out / "risks-by-level.png", dpi=150)
    plt.close(fig)

    # 2. Assets by classification
    cls = assets.assets_by_classification(conn)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.pie(list(cls.values()), labels=list(cls.keys()), autopct="%1.0f%%")
    ax.set_title("Assets by data classification (40 assets)")
    fig.tight_layout()
    fig.savefig(out / "assets-by-classification.png", dpi=150)
    plt.close(fig)

    # 3. Vendor risk tiers
    tiers = vendors.vendors_by_risk_tier(conn)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(list(tiers.keys()), [len(v) for v in tiers.values()],
           color="#c05621")
    ax.set_title("Vendors by latest risk tier (15 vendors)")
    ax.set_ylabel("Vendors")
    fig.tight_layout()
    fig.savefig(out / "vendors-by-risk-tier.png", dpi=150)
    plt.close(fig)

    # 4. Remediation by severity
    rem = remediation.remediation_summary(conn, TODAY)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(list(rem["by_severity"].keys()),
           list(rem["by_severity"].values()), color="#2f855a")
    ax.set_title("Open remediation items by severity")
    ax.set_ylabel("Items")
    fig.tight_layout()
    fig.savefig(out / "remediation-by-severity.png", dpi=150)
    plt.close(fig)
    print("charts:", rem)


if __name__ == "__main__":
    init_db(DB_PATH)
    conn = get_connection(DB_PATH)
    (BASE / "docs" / "screenshots").mkdir(parents=True, exist_ok=True)
    architecture()
    charts(conn)
    conn.close()
    print("diagrams written")
