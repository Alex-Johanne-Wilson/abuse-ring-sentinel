"""
Validation & Demonstration Script for Phase 5 Deterministic Risk Engine.
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon

Evaluates the Risk Engine across the held-out test dataset and demonstrates
end-to-end decision-making on 4 representative scenarios.
"""

import json
from pathlib import Path
from typing import Dict, Any, List
import pandas as pd
import numpy as np

import config
from risk_engine import RiskEngine
from risk_schema import RiskLevel, RecommendedAction, RiskDecision
from risk_rules import WEIGHT_MODEL, WEIGHT_NETWORK, WEIGHT_BEHAVIORAL, WEIGHT_HISTORICAL
from feature_engineering import FEATURE_COLUMNS as BASELINE_FEATURES
from network_features import NETWORK_FEATURE_COLUMNS
from train_network_model import COMBINED_FEATURE_COLUMNS
from train_baseline import split_temporal_dataset


def run_risk_engine_validation():
    print("=" * 80)
    print("PHASE 5: DETERMINISTIC RISK ENGINE VALIDATION & CASE DEMONSTRATION")
    print("=" * 80)
    
    # 1. Initialize Engine
    engine = RiskEngine()
    
    # 2. Load Held-Out Test Set
    enriched_file = config.DATA_DIR / "enriched_payment_data.csv"
    df = pd.read_csv(enriched_file)
    _, _, _, _, X_test, raw_test = split_temporal_dataset(df[COMBINED_FEATURE_COLUMNS], df)
    
    print(f"\nEvaluating Risk Engine across {len(raw_test):,} held-out test transactions...")
    
    decisions = engine.evaluate_batch(raw_test)
        
    raw_test = raw_test.copy()
    raw_test["risk_score"] = [d.risk_score for d in decisions]
    raw_test["risk_level"] = [d.risk_level.value for d in decisions]
    raw_test["action"] = [d.recommended_action.value for d in decisions]
    raw_test["guardrail"] = [d.guardrail_applied for d in decisions]
    
    # 3. Decision Breakdown
    total_txns = len(raw_test)
    allow_txns = (raw_test["action"] == "ALLOW").sum()
    review_txns = (raw_test["action"] == "REVIEW").sum()
    hold_txns = (raw_test["action"] == "HOLD").sum()
    
    print("\n[1] OPERATIONAL ACTION DISTRIBUTION (HELD-OUT TEST SET)")
    print(f"  * ALLOW:   {allow_txns:>6,} ({allow_txns/total_txns*100:>5.2f}%)  [Frictionless instant approval]")
    print(f"  * REVIEW:  {review_txns:>6,} ({review_txns/total_txns*100:>5.2f}%)  [Queued for human/async review]")
    print(f"  * HOLD:    {hold_txns:>6,} ({hold_txns/total_txns*100:>5.2f}%)  [Immediate hold for high-risk coordination]")
    
    print("\n[2] RISK LEVEL DISTRIBUTION")
    for lvl in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
        cnt = (raw_test["risk_level"] == lvl).sum()
        print(f"  * {lvl:<10}: {cnt:>6,} ({cnt/total_txns*100:>5.2f}%)")
        
    # 4. Action Effectiveness vs Ground-Truth
    fraud_txns = raw_test[raw_test["is_fraud"] == 1]
    legit_txns = raw_test[raw_test["is_fraud"] == 0]
    
    fraud_held = (fraud_txns["action"] == "HOLD").sum()
    fraud_reviewed = (fraud_txns["action"] == "REVIEW").sum()
    fraud_allowed = (fraud_txns["action"] == "ALLOW").sum()
    
    legit_allowed = (legit_txns["action"] == "ALLOW").sum()
    legit_reviewed = (legit_txns["action"] == "REVIEW").sum()
    legit_held = (legit_txns["action"] == "HOLD").sum()
    
    print("\n[3] ACTION ACCURACY MATRIX")
    print(f"                  ALLOW (Passed)     REVIEW (Investigate)     HOLD (Blocked)")
    print(f"  Actual Legit:   {legit_allowed:>10,} ({legit_allowed/len(legit_txns)*100:>5.1f}%)   {legit_reviewed:>14,} ({legit_reviewed/len(legit_txns)*100:>4.1f}%)    {legit_held:>10,} ({legit_held/len(legit_txns)*100:>4.1f}%)")
    print(f"  Actual Fraud:   {fraud_allowed:>10,} ({fraud_allowed/len(fraud_txns)*100:>5.1f}%)   {fraud_reviewed:>14,} ({fraud_reviewed/len(fraud_txns)*100:>4.1f}%)    {fraud_held:>10,} ({fraud_held/len(fraud_txns)*100:>4.1f}%)")
    
    total_fraud_volume = fraud_txns["amount"].sum()
    fraud_val_held = fraud_txns[fraud_txns["action"] == "HOLD"]["amount"].sum()
    fraud_val_reviewed = fraud_txns[fraud_txns["action"] == "REVIEW"]["amount"].sum()
    fraud_val_allowed = fraud_txns[fraud_txns["action"] == "ALLOW"]["amount"].sum()
    
    print(f"\n  * Total Fraud Exposure in Test:    INR {total_fraud_volume:>12,.2f}")
    print(f"  * Fraud Value Held (Blocked):      INR {fraud_val_held:>12,.2f} ({fraud_val_held/total_fraud_volume*100:.1f}%)")
    print(f"  * Fraud Value in Review Queue:     INR {fraud_val_reviewed:>12,.2f} ({fraud_val_reviewed/total_fraud_volume*100:.1f}%)")
    print(f"  * Total Fraud Value Protected:     INR {fraud_val_held+fraud_val_reviewed:>12,.2f} ({(fraud_val_held+fraud_val_reviewed)/total_fraud_volume*100:.1f}%)")
    print(f"  * Fraud Value Slipped (Allowed):   INR {fraud_val_allowed:>12,.2f} ({fraud_val_allowed/total_fraud_volume*100:.1f}%)")
    
    # 5. Representative Scenario Case Studies
    print("\n" + "=" * 80)
    print("[4] REPRESENTATIVE SCENARIO DECISION CASE STUDIES")
    print("=" * 80)
    
    # Scenario A: Normal Legitimate Transaction
    print("\n================================================================================")
    print("SCENARIO A: NORMAL INDEPENDENT LEGITIMATE TRANSACTION")
    print("================================================================================")
    sample_a = raw_test[raw_test["archetype"] == config.ARCHETYPE_LEGIT_STANDARD].head(1).iloc[0].to_dict()
    dec_a = engine.evaluate_transaction(sample_a)
    _print_full_decision(dec_a)
    
    # Scenario B: Legitimate Look-Alike Network (Corporate Shared IP)
    print("\n================================================================================")
    print("SCENARIO B: LEGITIMATE LOOK-ALIKE NETWORK (Corporate Office Shared IP)")
    print("================================================================================")
    sample_b = raw_test[(raw_test["archetype"] == config.ARCHETYPE_LEGIT_LOOKALIKE) & (raw_test["network_group_type"] == config.LOOKALIKE_OFFICE)].head(1).iloc[0].to_dict()
    dec_b = engine.evaluate_transaction(sample_b)
    _print_full_decision(dec_b)
    
    # Scenario C: Suspicious Individual Transaction (Account Takeover / Off-Hours Spike)
    print("\n================================================================================")
    print("SCENARIO C: SUSPICIOUS INDIVIDUAL TRANSACTION (Amount Spike / Off-Hours)")
    print("================================================================================")
    sample_c = raw_test[raw_test["archetype"] == config.ARCHETYPE_INDIVIDUAL_FRAUD].head(1).iloc[0].to_dict()
    dec_c = engine.evaluate_transaction(sample_c)
    _print_full_decision(dec_c)
    
    # Scenario D: Coordinated Fraud-Ring Transaction (Active Device / IP Ring Burst)
    print("\n================================================================================")
    print("SCENARIO D: COORDINATED FRAUD-RING TRANSACTION (Active Burst / Device Ring)")
    print("================================================================================")
    sample_d = raw_test[(raw_test["is_fraud"] == 1) & (raw_test["net_cluster_txn_velocity_15m"] >= 1)].head(1).iloc[0].to_dict()
    dec_d = engine.evaluate_transaction(sample_d)
    _print_full_decision(dec_d)

    # Scenario E: Beneficiary Mule Funnel Ring
    print("\n================================================================================")
    print("SCENARIO E: BENEFICIARY MULE FUNNEL RING (Multiple Payers into Single Collector)")
    print("================================================================================")
    sample_e = raw_test[(raw_test["archetype"] == config.ARCHETYPE_BENEFICIARY_RING) & (raw_test["net_beneficiary_unique_payers_24h"] >= 2)].head(1).iloc[0].to_dict()
    dec_e = engine.evaluate_transaction(sample_e)
    _print_full_decision(dec_e)


def _print_full_decision(d: RiskDecision):
    print(f"Transaction ID:       {d.transaction_id}")
    print(f"Decision Timestamp:   {d.decision_timestamp}")
    print(f"Risk Score:           {d.risk_score:.2f} / 100")
    print(f"Risk Level:           {d.risk_level.value}")
    print(f"Recommended Action:   {d.recommended_action.value}")
    print(f"Decision Confidence:  {d.confidence:.2f}")
    if d.guardrail_applied:
        print(f"Guardrail Override:   {d.guardrail_applied}")
    if d.fallback_status:
        print(f"Fallback Status:      {d.fallback_status}")
    print(f"\nSub-Scores Breakdown:")
    print(f"  * ML Model Score:    {d.sub_scores.model_score:.2f} (Weight: {int(WEIGHT_MODEL*100)}%)")
    print(f"  * Network Risk:      {d.sub_scores.network_score:.2f} (Weight: {int(WEIGHT_NETWORK*100)}%)")
    print(f"  * Behavioral Risk:   {d.sub_scores.behavioral_score:.2f} (Weight: {int(WEIGHT_BEHAVIORAL*100)}%)")
    print(f"  * Historical Risk:   {d.sub_scores.historical_score:.2f} (Weight: {int(WEIGHT_HISTORICAL*100)}%)")
    print(f"\nKey Structured Signals:")
    for sig in d.key_signals:
        print(f"  - {sig}")
    print(f"\nEvidence Bundle (Numerical Context):")
    ev = d.evidence
    print(f"  * Model Prob: {ev.model_probability:.4f} | Amount: INR {ev.amount:,.2f} ({ev.amount_to_avg_ratio:.1f}x baseline)")
    print(f"  * Device: {ev.device_unique_users} users on dev | IP: {ev.ip_unique_users} users on IP")
    print(f"  * Beneficiary: INR {ev.beneficiary_inflow_24h:,.2f} inflow in 24h across {ev.beneficiary_unique_payers_24h} payers")
    print(f"  * Neighborhood: {ev.direct_peers_count} direct peers | Max Peer Prior Risk: {ev.neighbor_max_prior_risk:.1f}/100")
    print(f"  * Burst Velocity: {ev.cluster_velocity_15m} txns in 15m")
    print(f"\nAudit Trail Record Schema:")
    print(f"  * Engine Version: {d.engine_version} | Model Version: {d.model_version}")
    print(f"  * Audit Snapshot Captured: Yes (Stored in audit_record)")


if __name__ == "__main__":
    run_risk_engine_validation()
