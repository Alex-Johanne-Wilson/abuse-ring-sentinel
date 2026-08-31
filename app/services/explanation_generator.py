from typing import Dict, List, Any


def deterministic_explanation(evidence: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a deterministic, template‑based explanation from the
    structured evidence dictionary.
    The output conforms to the LLM JSON schema but contains only data‑driven
    text. It never changes the risk decision.
    """
    reasons: List[str] = []

    # Beneficiary payer count
    if evidence.get("beneficiary_unique_payers_24h", 0) > 1:
        reasons.append(
            f"{evidence.get('beneficiary_unique_payers_24h')} unique payers transferred to the same beneficiary in the last 24 h."
        )

    # Neighbor prior risk
    if evidence.get("neighbor_max_prior_risk", 0.0) > 0.5:
        reasons.append(
            f"Connected neighbours have a high prior risk score ({evidence.get('neighbor_max_prior_risk'):.2f})."
        )

    # Device velocity
    if evidence.get("device_velocity_1h", 0) > 5:
        reasons.append(
            f"Device performed {evidence.get('device_velocity_1h')} transactions in the past hour, indicating rapid activity."
        )

    # IP velocity
    if evidence.get("ip_velocity_1h", 0) > 5:
        reasons.append(
            f"IP address saw {evidence.get('ip_velocity_1h')} transactions in the past hour."
        )

    # Shared infrastructure
    if evidence.get("shared_infra_ratio", 0.0) > 0.5:
        reasons.append(
            f"Transaction shares infrastructure (devices/IPs) with many other users (ratio {evidence.get('shared_infra_ratio'):.2f})."
        )

    # Generic fallback
    if not reasons:
        reasons.append("No strong anomalous signals were detected; transaction appears typical.")

    summary = "Transaction risk based on network and behavioral signals."
    return {
        "source": "deterministic",
        "summary": summary,
        "reasons": reasons,
    }
