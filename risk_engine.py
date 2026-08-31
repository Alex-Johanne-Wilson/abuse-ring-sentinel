"""
Deterministic Risk Engine Implementation.
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon

Orchestrates transaction risk evaluation, sub-score computation, guardrail enforcement,
fail-safe fallbacks, structured evidence generation, and audit logging.
"""

from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional
import numpy as np
import pandas as pd
import xgboost as xgb

import config
from feature_engineering import FEATURE_COLUMNS as BASELINE_FEATURES
from network_features import NETWORK_FEATURE_COLUMNS
from train_network_model import COMBINED_FEATURE_COLUMNS, NETWORK_MODEL_SAVE_PATH
from risk_schema import (
    RiskLevel, RecommendedAction, SubScores, EvidenceBundle, 
    AuditRecord, RiskDecision
)
from risk_rules import (
    calculate_network_subscore, calculate_behavioral_subscore,
    calculate_historical_subscore, evaluate_decision_guardrails,
    WEIGHT_MODEL, WEIGHT_NETWORK, WEIGHT_BEHAVIORAL, WEIGHT_HISTORICAL
)


class RiskEngine:
    def __init__(self, model_path: Optional[Path] = None, enable_ml: bool = True):
        self.engine_version = "v1.0.0"
        self.model_version = "xgb_network_v1"
        self.enable_ml = enable_ml
        self.model: Optional[xgb.XGBClassifier] = None
        
        # Load trained XGBoost model if available and enabled
        resolved_path = model_path or NETWORK_MODEL_SAVE_PATH
        if self.enable_ml and resolved_path.exists():
            try:
                self.model = xgb.XGBClassifier()
                self.model.load_model(str(resolved_path))
                print(f"[RiskEngine] Loaded ML model successfully from {resolved_path}")
            except Exception as e:
                print(f"[RiskEngine WARNING] Failed to load ML model: {e}. Running in rule-fallback mode.")
                self.model = None
        else:
            if not self.enable_ml:
                print("[RiskEngine] Initialized with ML model explicitly DISABLED (Fail-safe mode).")
            else:
                print(f"[RiskEngine WARNING] Model file not found at {resolved_path}. Running in rule-fallback mode.")

    def evaluate_transaction(
        self, 
        txn_data: Dict[str, Any], 
        network_features: Optional[Dict[str, Any]] = None,
        force_ml_failure: bool = False,
        force_network_failure: bool = False
    ) -> RiskDecision:
        """
        Evaluates a single transaction point-in-time and returns a structured RiskDecision.
        """
        t_id = str(txn_data.get("transaction_id", f"TXN_{int(datetime.now().timestamp())}"))
        now_ts = str(txn_data.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        
        # 1. Input Validation & Error Guard
        is_valid, err_msg = self._validate_input(txn_data)
        if not is_valid:
            return self._create_invalid_input_fallback(t_id, now_ts, err_msg, txn_data)
            
        # 2. Merge all feature attributes
        merged_feat: Dict[str, Any] = {**txn_data}
        fallback_status = None
        
        if network_features:
            merged_feat.update(network_features)
            
        has_any_network_feat = any(k.startswith("net_") for k in merged_feat.keys())
        
        if force_network_failure:
            fallback_status = "network_degraded"
            for col in NETWORK_FEATURE_COLUMNS:
                merged_feat[col] = 0.0
        elif not has_any_network_feat:
            fallback_status = "network_degraded"
            for col in NETWORK_FEATURE_COLUMNS:
                merged_feat[col] = 0.0
        else:
            # Fill only missing columns with 0.0 without overwriting present values
            for col in NETWORK_FEATURE_COLUMNS:
                if col not in merged_feat:
                    merged_feat[col] = 0.0
            
        # 3. Model Inference (or Fallback)
        p_model = 0.0
        model_score = 0.0
        
        if force_ml_failure or self.model is None or not self.enable_ml:
            fallback_status = "ml_unavailable" if fallback_status is None else f"{fallback_status}_and_ml_unavailable"
        else:
            try:
                # Prepare feature vector for model
                row_df = pd.DataFrame([merged_feat])
                # Ensure all 55 features exist
                for col in COMBINED_FEATURE_COLUMNS:
                    if col not in row_df.columns:
                        row_df[col] = 0.0
                feat_vec = row_df[COMBINED_FEATURE_COLUMNS]
                p_model = float(self.model.predict_proba(feat_vec)[0, 1])
                model_score = float(np.clip(p_model * 100.0, 0.0, 100.0))
            except Exception as e:
                print(f"[RiskEngine WARNING] Model prediction error: {e}. Triggering ML fallback.")
                fallback_status = "ml_inference_error"
                p_model = 0.0
                model_score = 0.0

        # 4. Compute Deterministic Sub-Scores & Signal Strings
        net_score, net_signals = calculate_network_subscore(merged_feat)
        beh_score, beh_signals = calculate_behavioral_subscore(merged_feat)
        hist_score, hist_signals = calculate_historical_subscore(merged_feat)
        
        # In ML fallback mode, substitute model score with calibrated deterministic network & behavioral fusion
        if "ml" in (fallback_status or ""):
            model_score = (net_score * 0.60) + (beh_score * 0.30) + (hist_score * 0.10)
            p_model = model_score / 100.0
            
        sub_scores = SubScores(
            model_score=float(np.round(model_score, 2)),
            network_score=float(np.round(net_score, 2)),
            behavioral_score=float(np.round(beh_score, 2)),
            historical_score=float(np.round(hist_score, 2))
        )
        
        # 5. Risk Fusion (Transparent Weighted Formula)
        if fallback_status == "network_degraded":
            # Rebalance weights when network is degraded
            fused_score = (model_score * 0.65) + (beh_score * 0.25) + (hist_score * 0.10)
        else:
            fused_score = (
                WEIGHT_MODEL * model_score +
                WEIGHT_NETWORK * net_score +
                WEIGHT_BEHAVIORAL * beh_score +
                WEIGHT_HISTORICAL * hist_score
            )
            
        # 6. Evaluate Operational Guardrails & Action Thresholds
        final_score, risk_level, action, confidence, guardrail = evaluate_decision_guardrails(
            fused_score=fused_score,
            sub_scores=sub_scores,
            feat=merged_feat
        )
        
        if fallback_status:
            confidence = max(0.40, confidence - 0.20) # Lower confidence under fallback
            
        # 7. Collect Structured Key Signals
        all_signals = []
        if p_model >= 0.70:
            all_signals.append(f"Network-aware ML risk model output high fraud probability: {p_model:.3f}")
        all_signals.extend(net_signals)
        all_signals.extend(beh_signals)
        all_signals.extend(hist_signals)
        if not all_signals:
            all_signals.append("Standard transaction profile with normal network & behavioral baselines.")
            
        # 8. Construct Evidence Bundle (Exact Numerical Context)
        evidence = EvidenceBundle(
            model_probability=float(np.round(p_model, 4)),
            device_unique_users=int(merged_feat.get("net_device_unique_users_hist", 1)),
            device_velocity_1h=int(merged_feat.get("net_device_txn_velocity_1h", 0)),
            ip_unique_users=int(merged_feat.get("net_ip_unique_users_hist", 1)),
            ip_velocity_1h=int(merged_feat.get("net_ip_txn_velocity_1h", 0)),
            cluster_velocity_15m=int(merged_feat.get("net_cluster_txn_velocity_15m", 0)),
            beneficiary_inflow_24h=float(merged_feat.get("net_beneficiary_inflow_sum_24h", 0.0)),
            beneficiary_unique_payers_24h=int(merged_feat.get("net_beneficiary_unique_payers_24h", 0)),
            direct_peers_count=int(merged_feat.get("net_user_total_direct_peers", 0)),
            two_hop_users_count=int(merged_feat.get("net_user_2hop_reachable_users", 0)),
            neighbor_max_prior_risk=float(merged_feat.get("net_neighbor_max_prior_risk", 0.0)),
            amount=float(merged_feat.get("amount", 0.0)),
            amount_to_avg_ratio=float(merged_feat.get("amount_to_avg_ratio", 1.0)),
            account_age_days=int(merged_feat.get("account_age_days", 0)),
            user_prior_risk=float(merged_feat.get("user_risk_score_prior", 0.0)),
            is_p2p=int(merged_feat.get("is_p2p", 0)),
            is_night=int(merged_feat.get("is_night", 0)),
            shared_infra_ratio=float(merged_feat.get("net_user_shared_infra_ratio", 0.0))
        )
        
        # 9. Immutable Audit Trail Snapshot
        audit = AuditRecord(
            transaction_id=t_id,
            decision_timestamp=now_ts,
            engine_version=self.engine_version,
            model_version=self.model_version if not fallback_status else f"{self.model_version}_fallback",
            risk_score=float(np.round(final_score, 2)),
            risk_level=risk_level.value,
            recommended_action=action.value,
            sub_scores=asdict(sub_scores),
            key_signals=all_signals,
            evidence=asdict(evidence),
            confidence=float(np.round(confidence, 3)),
            fallback_status=fallback_status,
            guardrail_applied=guardrail
        )
        
        return RiskDecision(
            transaction_id=t_id,
            risk_score=float(np.round(final_score, 2)),
            risk_level=risk_level,
            recommended_action=action,
            confidence=float(np.round(confidence, 3)),
            sub_scores=sub_scores,
            key_signals=all_signals,
            evidence=evidence,
            decision_timestamp=now_ts,
            engine_version=self.engine_version,
            model_version=self.model_version,
            fallback_status=fallback_status,
            guardrail_applied=guardrail,
            audit_record=audit
        )

    def evaluate_batch(self, df: pd.DataFrame) -> List[RiskDecision]:
        """
        High-performance vectorized batch evaluation for large transaction streams.
        """
        # 1. Batch model inference
        p_models = np.zeros(len(df))
        if self.enable_ml and self.model is not None:
            feat_df = df.copy()
            for col in COMBINED_FEATURE_COLUMNS:
                if col not in feat_df.columns:
                    feat_df[col] = 0.0
            p_models = self.model.predict_proba(feat_df[COMBINED_FEATURE_COLUMNS])[:, 1]
            
        decisions = []
        for i, (_, row) in enumerate(df.iterrows()):
            row_dict = row.to_dict()
            # If batch model predicted, pass precomputed p_model
            p_m = float(p_models[i])
            model_s = float(np.clip(p_m * 100.0, 0.0, 100.0))
            
            t_id = str(row_dict.get("transaction_id", f"TXN_{i}"))
            now_ts = str(row_dict.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            
            net_score, net_signals = calculate_network_subscore(row_dict)
            beh_score, beh_signals = calculate_behavioral_subscore(row_dict)
            hist_score, hist_signals = calculate_historical_subscore(row_dict)
            
            sub_scores = SubScores(
                model_score=float(np.round(model_s, 2)),
                network_score=float(np.round(net_score, 2)),
                behavioral_score=float(np.round(beh_score, 2)),
                historical_score=float(np.round(hist_score, 2))
            )
            
            fused_score = (
                WEIGHT_MODEL * model_s +
                WEIGHT_NETWORK * net_score +
                WEIGHT_BEHAVIORAL * beh_score +
                WEIGHT_HISTORICAL * hist_score
            )
            
            final_score, risk_level, action, confidence, guardrail = evaluate_decision_guardrails(
                fused_score=fused_score,
                sub_scores=sub_scores,
                feat=row_dict
            )
            
            all_signals = []
            if p_m >= 0.70:
                all_signals.append(f"Network-aware ML risk model output high fraud probability: {p_m:.3f}")
            all_signals.extend(net_signals)
            all_signals.extend(beh_signals)
            all_signals.extend(hist_signals)
            if not all_signals:
                all_signals.append("Standard transaction profile with normal network & behavioral baselines.")
                
            evidence = EvidenceBundle(
                model_probability=float(np.round(p_m, 4)),
                device_unique_users=int(row_dict.get("net_device_unique_users_hist", 1)),
                device_velocity_1h=int(row_dict.get("net_device_txn_velocity_1h", 0)),
                ip_unique_users=int(row_dict.get("net_ip_unique_users_hist", 1)),
                ip_velocity_1h=int(row_dict.get("net_ip_txn_velocity_1h", 0)),
                cluster_velocity_15m=int(row_dict.get("net_cluster_txn_velocity_15m", 0)),
                beneficiary_inflow_24h=float(row_dict.get("net_beneficiary_inflow_sum_24h", 0.0)),
                beneficiary_unique_payers_24h=int(row_dict.get("net_beneficiary_unique_payers_24h", 0)),
                direct_peers_count=int(row_dict.get("net_user_total_direct_peers", 0)),
                two_hop_users_count=int(row_dict.get("net_user_2hop_reachable_users", 0)),
                neighbor_max_prior_risk=float(row_dict.get("net_neighbor_max_prior_risk", 0.0)),
                amount=float(row_dict.get("amount", 0.0)),
                amount_to_avg_ratio=float(row_dict.get("amount_to_avg_ratio", 1.0)),
                account_age_days=int(row_dict.get("account_age_days", 0)),
                user_prior_risk=float(row_dict.get("user_risk_score_prior", 0.0)),
                is_p2p=int(row_dict.get("is_p2p", 0)),
                is_night=int(row_dict.get("is_night", 0)),
                shared_infra_ratio=float(row_dict.get("net_user_shared_infra_ratio", 0.0))
            )
            
            audit = AuditRecord(
                transaction_id=t_id,
                decision_timestamp=now_ts,
                engine_version=self.engine_version,
                model_version=self.model_version,
                risk_score=float(np.round(final_score, 2)),
                risk_level=risk_level.value,
                recommended_action=action.value,
                sub_scores=asdict(sub_scores),
                key_signals=all_signals,
                evidence=asdict(evidence),
                confidence=float(np.round(confidence, 3)),
                fallback_status=None,
                guardrail_applied=guardrail
            )
            
            decisions.append(RiskDecision(
                transaction_id=t_id,
                risk_score=float(np.round(final_score, 2)),
                risk_level=risk_level,
                recommended_action=action,
                confidence=float(np.round(confidence, 3)),
                sub_scores=sub_scores,
                key_signals=all_signals,
                evidence=evidence,
                decision_timestamp=now_ts,
                engine_version=self.engine_version,
                model_version=self.model_version,
                fallback_status=None,
                guardrail_applied=guardrail,
                audit_record=audit
            ))
        return decisions

    def _validate_input(self, txn: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """Validates critical transaction input fields."""
        if not isinstance(txn, dict):
            return False, "Input transaction must be a dictionary object."
        if "amount" in txn:
            try:
                amt = float(txn["amount"])
                if amt <= 0.0:
                    return False, f"Invalid transaction amount: {amt} (must be positive)."
            except (ValueError, TypeError):
                return False, f"Non-numeric transaction amount: {txn['amount']}"
        return True, None

    def _create_invalid_input_fallback(self, t_id: str, ts: str, err: str, raw_txn: Dict[str, Any]) -> RiskDecision:
        """Safe fallback for invalid input payloads."""
        sub = SubScores(model_score=50.0, network_score=50.0, behavioral_score=50.0, historical_score=50.0)
        evidence = EvidenceBundle(
            model_probability=0.5, device_unique_users=0, device_velocity_1h=0,
            ip_unique_users=0, ip_velocity_1h=0, cluster_velocity_15m=0,
            beneficiary_inflow_24h=0.0, beneficiary_unique_payers_24h=0,
            direct_peers_count=0, two_hop_users_count=0, neighbor_max_prior_risk=0.0,
            amount=0.0, amount_to_avg_ratio=1.0, account_age_days=0, user_prior_risk=0.0,
            is_p2p=0, is_night=0, shared_infra_ratio=0.0, extra_details={"validation_error": err}
        )
        signals = [f"Input validation error: {err}. Held for operational review."]
        audit = AuditRecord(
            transaction_id=t_id, decision_timestamp=ts, engine_version=self.engine_version,
            model_version="none", risk_score=50.0, risk_level=RiskLevel.HIGH.value,
            recommended_action=RecommendedAction.REVIEW.value, sub_scores=asdict(sub),
            key_signals=signals, evidence=asdict(evidence), confidence=0.20,
            fallback_status="invalid_input_rejected", guardrail_applied="INPUT_VALIDATION_ERROR"
        )
        return RiskDecision(
            transaction_id=t_id, risk_score=50.0, risk_level=RiskLevel.HIGH,
            recommended_action=RecommendedAction.REVIEW, confidence=0.20,
            sub_scores=sub, key_signals=signals, evidence=evidence, decision_timestamp=ts,
            engine_version=self.engine_version, model_version="none",
            fallback_status="invalid_input_rejected", guardrail_applied="INPUT_VALIDATION_ERROR",
            audit_record=audit
        )
