"""
Data Schemas and Structures for the Deterministic Risk Engine.
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon
"""

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Dict, List, Any, Optional
import datetime


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class RecommendedAction(str, Enum):
    ALLOW = "ALLOW"
    REVIEW = "REVIEW"
    HOLD = "HOLD"


@dataclass
class SubScores:
    model_score: float         # 0.0 to 100.0 (ML model probability * 100)
    network_score: float       # 0.0 to 100.0 (Network risk component)
    behavioral_score: float    # 0.0 to 100.0 (Amount anomaly & timing component)
    historical_score: float    # 0.0 to 100.0 (Account prior risk & age baseline)


@dataclass
class EvidenceBundle:
    # Actual numerical & structural metrics at scoring time
    model_probability: float
    device_unique_users: int
    device_velocity_1h: int
    ip_unique_users: int
    ip_velocity_1h: int
    cluster_velocity_15m: int
    beneficiary_inflow_24h: float
    beneficiary_unique_payers_24h: int
    direct_peers_count: int
    two_hop_users_count: int
    neighbor_max_prior_risk: float
    amount: float
    amount_to_avg_ratio: float
    account_age_days: int
    user_prior_risk: float
    is_p2p: int
    is_night: int
    shared_infra_ratio: float
    extra_details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuditRecord:
    transaction_id: str
    decision_timestamp: str
    engine_version: str
    model_version: str
    risk_score: float
    risk_level: str
    recommended_action: str
    sub_scores: Dict[str, float]
    key_signals: List[str]
    evidence: Dict[str, Any]
    confidence: float
    fallback_status: Optional[str]
    guardrail_applied: Optional[str]


@dataclass
class RiskDecision:
    transaction_id: str
    risk_score: float                   # 0.0 to 100.0
    risk_level: RiskLevel               # LOW, MEDIUM, HIGH, CRITICAL
    recommended_action: RecommendedAction # ALLOW, REVIEW, HOLD
    confidence: float                   # 0.0 to 1.0
    sub_scores: SubScores
    key_signals: List[str]
    evidence: EvidenceBundle
    decision_timestamp: str
    engine_version: str = "v1.0.0"
    model_version: str = "xgb_network_v1"
    fallback_status: Optional[str] = None
    guardrail_applied: Optional[str] = None
    audit_record: Optional[AuditRecord] = None

    def to_dict(self) -> Dict[str, Any]:
        """Converts decision to a JSON-serializable dictionary."""
        d = asdict(self)
        d["risk_level"] = self.risk_level.value
        d["recommended_action"] = self.recommended_action.value
        return d
