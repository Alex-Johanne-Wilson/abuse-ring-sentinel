from typing import Dict, Any


def build_structured_evidence(decision) -> Dict[str, Any]:
    """Extract a JSON‑serialisable evidence dict from a RiskDecision.
    The RiskDecision contains an `evidence` dataclass populated by the RiskEngine.
    We expose only fields that are safe for public consumption and that map
    directly to computed feature values.
    """
    ev = decision.evidence
    # The EvidenceBundle dataclass already stores numeric fields; we simply
    # copy them into a dictionary, omitting any that are None.
    evidence_dict: Dict[str, Any] = {
        "model_probability": ev.model_probability,
        "device_unique_users": ev.device_unique_users,
        "device_velocity_1h": ev.device_velocity_1h,
        "ip_unique_users": ev.ip_unique_users,
        "ip_velocity_1h": ev.ip_velocity_1h,
        "cluster_velocity_15m": ev.cluster_velocity_15m,
        "beneficiary_inflow_24h": ev.beneficiary_inflow_24h,
        "beneficiary_unique_payers_24h": ev.beneficiary_unique_payers_24h,
        "direct_peers_count": ev.direct_peers_count,
        "two_hop_users_count": ev.two_hop_users_count,
        "neighbor_max_prior_risk": ev.neighbor_max_prior_risk,
        "amount": ev.amount,
        "amount_to_avg_ratio": ev.amount_to_avg_ratio,
        "account_age_days": ev.account_age_days,
        "user_prior_risk": ev.user_prior_risk,
        "is_p2p": ev.is_p2p,
        "is_night": ev.is_night,
        "shared_infra_ratio": ev.shared_infra_ratio,
    }
    # Remove keys with None (defensive)
    evidence_dict = {k: v for k, v in evidence_dict.items() if v is not None}
    return evidence_dict
