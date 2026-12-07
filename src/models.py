"""Pure scoring and classification helpers (no I/O, fully unit-testable).

Risk model: likelihood (1-5) x impact (1-5) = score (1-25).
Vendor risk: questionnaire percentage -> tier.
Data classification: Public / Internal / Confidential / Restricted.
BIA: RTO/RPO in hours, criticality tiers, MTD must be >= RTO.
"""

DATA_CLASSIFICATIONS = ["Public", "Internal", "Confidential", "Restricted"]
CLASSIFICATION_ORDER = {c: i for i, c in enumerate(DATA_CLASSIFICATIONS)}

CRITICALITY = ["Low", "Medium", "High", "Critical"]
BIA_TIERS = ["Tier 1 - Critical", "Tier 2 - Important",
             "Tier 3 - Normal", "Tier 4 - Low"]


def risk_score(likelihood, impact):
    """Return likelihood x impact. Both must be ints 1-5."""
    if not (isinstance(likelihood, int) and isinstance(impact, int)):
        raise TypeError("likelihood and impact must be integers")
    if not 1 <= likelihood <= 5 or not 1 <= impact <= 5:
        raise ValueError("likelihood and impact must be between 1 and 5")
    return likelihood * impact


def risk_level(score):
    """Map a 1-25 risk score to a level."""
    if not 1 <= score <= 25:
        raise ValueError("score must be between 1 and 25")
    if score >= 20:
        return "Critical"
    if score >= 12:
        return "High"
    if score >= 6:
        return "Medium"
    return "Low"


def residual_score(inherent, treatment_effectiveness):
    """Residual = inherent * (1 - effectiveness). Effectiveness 0.0-0.9.

    Returns an int clamped to 1..25.
    """
    if not 0.0 <= treatment_effectiveness <= 0.9:
        raise ValueError("treatment_effectiveness must be 0.0-0.9")
    return max(1, min(25, round(inherent * (1 - treatment_effectiveness))))


def vendor_risk_tier(score_pct):
    """Questionnaire percentage (0-100, higher = more risk) -> tier."""
    if not 0 <= score_pct <= 100:
        raise ValueError("score_pct must be 0-100")
    if score_pct >= 70:
        return "Critical"
    if score_pct >= 50:
        return "High"
    if score_pct >= 25:
        return "Medium"
    return "Low"


def questionnaire_pct(score, max_score):
    """Return percentage of risk points found (0-100)."""
    if max_score <= 0:
        raise ValueError("max_score must be positive")
    if score < 0 or score > max_score:
        raise ValueError("score must be between 0 and max_score")
    return round(score / max_score * 100, 1)


def classify_data(asset_type, contains_pii, contains_financial,
                   contains_trade_secret):
    """Classify an asset's data. Most sensitive flag wins."""
    if contains_trade_secret:
        return "Restricted"
    if contains_financial or contains_pii:
        return "Confidential"
    if asset_type in ("Server", "Database", "Application", "Network"):
        return "Internal"
    return "Public"


def bia_tier_for_rto(rto_hours):
    """Map RTO hours to a criticality tier."""
    if rto_hours < 0:
        raise ValueError("RTO cannot be negative")
    if rto_hours <= 4:
        return "Tier 1 - Critical"
    if rto_hours <= 24:
        return "Tier 2 - Important"
    if rto_hours <= 72:
        return "Tier 3 - Normal"
    return "Tier 4 - Low"


def bia_valid(rto_hours, rpo_hours, mtd_hours):
    """Validate BIA numbers: RTO/RPO >= 0, RPO <= RTO, RTO <= MTD."""
    if rto_hours < 0 or rpo_hours < 0 or mtd_hours < 0:
        return False
    if rpo_hours > rto_hours:
        return False
    if rto_hours > mtd_hours:
        return False
    return True


def overdue(due_date, today, completed=False):
    """True if due_date (YYYY-MM-DD) is before today and not completed."""
    if completed or not due_date:
        return False
    return due_date < today


def severity_rank(severity):
    """Numeric rank for sorting: Critical first."""
    return {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}.get(severity, 0)


def onboarding_next_step(current_status):
    """Onboarding workflow: next step after the given status."""
    flow = ["Intake", "Questionnaire Sent", "Questionnaire Received",
            "Risk Assessment", "Security Review", "Approved",
            "Onboarded"]
    if current_status not in flow:
        raise ValueError(f"unknown onboarding status: {current_status}")
    idx = flow.index(current_status)
    return flow[idx + 1] if idx + 1 < len(flow) else None


def access_review_outcome(accounts_reviewed, accounts_removed):
    """Summarise an access review outcome."""
    if accounts_reviewed <= 0:
        raise ValueError("accounts_reviewed must be positive")
    if accounts_removed < 0 or accounts_removed > accounts_reviewed:
        raise ValueError("accounts_removed out of range")
    pct = round(accounts_removed / accounts_reviewed * 100, 1)
    if accounts_removed == 0:
        return f"No changes required ({pct}% removed)"
    return f"{accounts_removed} of {accounts_reviewed} accounts removed ({pct}%)"
