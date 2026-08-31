"""
Deterministic Risk Rules, Sub-Score Calculators, and Guardrail Logic.
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon
"""

from typing import Dict, List, Tuple, Any, Optional
import numpy as np
from risk_schema import RiskLevel, RecommendedAction, SubScores, EvidenceBundle


# Threshold Constants (Tuned and Validated on Validation Set)
THRESH_ALLOW_MAX = 40.0
THRESH_REVIEW_MAX = 75.0

# Fusion Weights
WEIGHT_MODEL = 0.40
WEIGHT_NETWORK = 0.35
WEIGHT_BEHAVIORAL = 0.15
WEIGHT_HISTORICAL = 0.10


def calculate_network_subscore(feat: Dict[str, Any]) -> Tuple[float, List[str]]:
    """
    Computes deterministic 0-100 Network Risk Sub-Score and extracts key network signals.
    """
    score = 0.0
    signals = []
    
    # 1. Temporal Coordination / Burst (Up to 30 pts)
    v15m = float(feat.get("net_cluster_txn_velocity_15m", 0))
    if v15m >= 3:
        score += 30.0
        signals.append(f"Severe cluster burst: {int(v15m)} coordinated transactions in last 15 minutes")
    elif v15m >= 1:
        score += 18.0
        signals.append(f"Elevated cluster burst: {int(v15m)} coordinated transactions in last 15 minutes")
        
    # 2. Shared Infrastructure Velocity (Up to 25 pts)
    ip_v1h = float(feat.get("net_ip_txn_velocity_1h", 0))
    dev_v1h = float(feat.get("net_device_txn_velocity_1h", 0))
    max_infra_vel = max(ip_v1h, dev_v1h)
    if max_infra_vel >= 3:
        score += 25.0
        signals.append(f"High infrastructure velocity: {int(max_infra_vel)} transactions on shared device/IP in 1h")
    elif max_infra_vel >= 1:
        score += 12.0
        signals.append(f"Active infrastructure velocity: {int(max_infra_vel)} transactions on shared device/IP in 1h")
        
    # 3. Beneficiary Funnel & Mule Concentration (Up to 25 pts)
    ben_payers_24h = int(feat.get("net_beneficiary_unique_payers_24h", 0))
    ben_inflow_24h = float(feat.get("net_beneficiary_inflow_sum_24h", 0.0))
    
    if ben_payers_24h >= 4 or ben_inflow_24h >= 15000.0:
        score += 25.0
        signals.append(f"Beneficiary funnel active: INR {ben_inflow_24h:,.2f} received across {ben_payers_24h} distinct accounts in 24h")
    elif ben_payers_24h >= 2 or ben_inflow_24h >= 5000.0:
        score += 15.0
        signals.append(f"Beneficiary concentration: INR {ben_inflow_24h:,.2f} received across {ben_payers_24h} accounts in 24h")
        
    # 4. Neighborhood Prior Risk Exposure (Up to 20 pts)
    max_prior = float(feat.get("net_neighbor_max_prior_risk", 0.0))
    high_risk_peers = int(feat.get("net_neighbor_high_prior_risk_count", 0))
    
    if high_risk_peers >= 1 or max_prior >= 60.0:
        score += 20.0
        signals.append(f"High-risk network anchor: Connected to peer with prior risk indicator of {max_prior:.1f}/100")
    elif max_prior >= 30.0:
        score += 10.0
        signals.append(f"Moderate risk in neighborhood: Connected to peer with prior risk {max_prior:.1f}/100")
        
    # 5. Shared Device / IP Recycling (Up to 15 pts)
    dev_users_1h = int(feat.get("net_device_unique_users_1h", 1))
    ip_users_1h = int(feat.get("net_ip_unique_users_1h", 1))
    
    if dev_users_1h >= 2:
        score += 15.0
        signals.append(f"Rapid device recycling: {dev_users_1h} distinct user accounts transacted on same device within 1h")
    elif ip_users_1h >= 3:
        score += 10.0
        signals.append(f"Synchronized IP activity: {ip_users_1h} distinct user accounts transacted from same IP within 1h")
        
    # 6. Look-Alike Safe Filter (Discount innocent office/family sharing)
    ip_users_hist = int(feat.get("net_ip_unique_users_hist", 1))
    if ip_users_hist >= 4 and ip_v1h <= 1 and v15m == 0 and ben_inflow_24h == 0.0 and max_prior < 25.0:
        score = max(0.0, score - 15.0)
        signals.append("Benign shared IP indicator: Multi-user corporate/campus pattern with zero coordination")
        
    return min(100.0, max(0.0, score)), signals


def calculate_behavioral_subscore(feat: Dict[str, Any]) -> Tuple[float, List[str]]:
    """
    Computes deterministic 0-100 Behavioral Risk Sub-Score and extracts signals.
    """
    score = 0.0
    signals = []
    
    ratio = float(feat.get("amount_to_avg_ratio", 1.0))
    amt = float(feat.get("amount", 0.0))
    u_vel_1h = float(feat.get("user_txn_velocity_1h", 0))
    is_night = int(feat.get("is_night", 0))
    time_prev = float(feat.get("user_time_since_prev_txn_sec", 86400.0))
    
    # 1. Amount Deviation (Up to 50 pts)
    if ratio >= 6.0 and amt >= 5000.0:
        score += 50.0
        signals.append(f"Severe amount spike: INR {amt:,.2f} is {ratio:.1f}x higher than user average")
    elif ratio >= 3.5:
        score += 30.0
        signals.append(f"Elevated amount: INR {amt:,.2f} is {ratio:.1f}x higher than user average")
    elif ratio >= 2.0:
        score += 15.0
        
    # 2. Account Velocity Burst (Up to 30 pts)
    if u_vel_1h >= 3 or time_prev < 120.0:
        score += 30.0
        signals.append(f"Rapid velocity burst: {int(u_vel_1h)} transactions by this user in last hour ({time_prev:.0f}s since previous)")
    elif u_vel_1h >= 1:
        score += 15.0
        
    # 3. Off-Hours / Late Night (Up to 20 pts)
    if is_night == 1 and (ratio >= 2.0 or u_vel_1h >= 1 or amt >= 3000.0):
        score += 20.0
        signals.append("Off-hours high-velocity transaction (executed between 00:00 and 06:00)")
        
    return min(100.0, max(0.0, score)), signals


def calculate_historical_subscore(feat: Dict[str, Any]) -> Tuple[float, List[str]]:
    """
    Computes deterministic 0-100 Historical Account Risk Sub-Score.
    """
    score = 0.0
    signals = []
    
    prior_risk = float(feat.get("user_risk_score_prior", 0.0))
    # Safely obtain account_age_days; default to 100 if missing or None
    raw_age = feat.get("account_age_days")
    age_days = int(raw_age) if raw_age is not None else 100
    
    # Prior Risk Base (Up to 70 pts)
    score += (prior_risk * 0.70)
    if prior_risk >= 50.0:
        signals.append(f"Account has high baseline prior risk history: {prior_risk:.1f}/100")
    elif prior_risk >= 20.0:
        score += 10.0
        
    # Fresh Account Penalty (Up to 30 pts)
    if age_days < 10:
        score += 25.0
        signals.append(f"Brand new account: Onboarded only {age_days} days ago")
    elif age_days < 30:
        score += 10.0
        
    return min(100.0, max(0.0, score)), signals


def evaluate_decision_guardrails(
    fused_score: float,
    sub_scores: SubScores,
    feat: Dict[str, Any]
) -> Tuple[float, RiskLevel, RecommendedAction, float, Optional[str]]:
    """
    Applies deterministic guardrails, signal disagreement handling, and threshold mapping.
    Returns: (final_score, risk_level, recommended_action, confidence, guardrail_applied)
    """
    score = fused_score
    guardrail = None
    confidence = 0.88
    
    v15m = float(feat.get("net_cluster_txn_velocity_15m", 0))
    ben_payers_24h = int(feat.get("net_beneficiary_unique_payers_24h", 0))
    ben_inflow_24h = float(feat.get("net_beneficiary_inflow_sum_24h", 0.0))
    max_neighbor_prior = float(feat.get("net_neighbor_max_prior_risk", 0.0))
    
    # GUARDRAIL 1: Hard Critical Coordinated Burst Trigger (HOLD)
    if v15m >= 3 or (ben_payers_24h >= 4 and ben_inflow_24h >= 15000.0):
        if score < 80.0:
            score = max(score, 85.0)
            guardrail = "CRITICAL_COORDINATION_OVERRIDE"
            confidence = 0.95
            
    # GUARDRAIL 2: High Prior Risk Neighbor Connection
    elif max_neighbor_prior >= 80.0 and float(feat.get("amount", 0.0)) >= 5000.0:
        if score < 75.0:
            score = max(score, 78.0)
            guardrail = "RISKY_ANCHOR_OVERRIDE"
            confidence = 0.92
            
    # GUARDRAIL 3: Signal Disagreement Policy (Per Design Doc Part I)
    # Take max if any deterministic sub-score indicates high standalone risk
    max_sub = max(sub_scores.network_score, sub_scores.behavioral_score)
    if max_sub >= 65.0 and score < 45.0:
        score = max(score, 48.0)
        guardrail = "SIGNAL_DISAGREEMENT_REVIEW_OVERRIDE"
        confidence = 0.75

    # GUARDRAIL 4: Moderate Coordinated Activity Review
    # Elevate any transaction with a non‑trivial network sub‑score (>=15) that
    # otherwise falls into the MEDIUM range (20‑<40) to the REVIEW threshold.
    if sub_scores.network_score >= 15.0 and 20.0 <= score < THRESH_ALLOW_MAX:
        score = THRESH_ALLOW_MAX
        guardrail = "NETWORK_COORDINATED_REVIEW"
        confidence = 0.80

    score = min(100.0, max(0.0, score))
        
    score = min(100.0, max(0.0, score))
    
    # Map Score to Risk Level and Action
    if score >= THRESH_REVIEW_MAX:
        risk_level = RiskLevel.CRITICAL
        action = RecommendedAction.HOLD
    elif score >= THRESH_ALLOW_MAX:
        risk_level = RiskLevel.HIGH
        action = RecommendedAction.REVIEW
    elif score >= 20.0:
        risk_level = RiskLevel.MEDIUM
        action = RecommendedAction.ALLOW
    else:
        risk_level = RiskLevel.LOW
        action = RecommendedAction.ALLOW
        
    return score, risk_level, action, confidence, guardrail
