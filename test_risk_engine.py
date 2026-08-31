"""
Unit Tests for Phase 5 Deterministic Risk Engine.
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon
"""

import unittest
from risk_engine import RiskEngine
from risk_schema import RiskLevel, RecommendedAction


class TestRiskEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = RiskEngine()

    def test_01_clearly_legitimate_transaction_allowed(self):
        """Test 1: Clearly legitimate transaction receives ALLOW decision and low score."""
        txn = {
            "transaction_id": "TXN_TEST_001",
            "amount": 450.0,
            "user_avg_amount": 500.0,
            "amount_to_avg_ratio": 0.9,
            "account_age_days": 350,
            "user_risk_score_prior": 2.5,
            "user_txn_velocity_1h": 0,
            "is_night": 0,
            "net_cluster_txn_velocity_15m": 0,
            "net_device_txn_velocity_1h": 0,
            "net_ip_txn_velocity_1h": 0,
            "net_beneficiary_inflow_sum_24h": 0.0,
            "net_neighbor_max_prior_risk": 5.0,
            "net_device_unique_users_hist": 1,
            "net_ip_unique_users_hist": 1
        }
        decision = self.engine.evaluate_transaction(txn)
        self.assertLess(decision.risk_score, 40.0)
        self.assertEqual(decision.recommended_action, RecommendedAction.ALLOW)
        self.assertIn(decision.risk_level, [RiskLevel.LOW, RiskLevel.MEDIUM])
        self.assertGreater(decision.confidence, 0.80)

    def test_02_moderately_suspicious_transaction_review(self):
        """Test 2: Moderately suspicious transaction (e.g. uncharacteristic spike) routes to REVIEW."""
        txn = {
            "transaction_id": "TXN_TEST_002",
            "amount": 8500.0,
            "user_avg_amount": 1200.0,
            "amount_to_avg_ratio": 7.1,
            "account_age_days": 180,
            "user_risk_score_prior": 22.0,
            "user_txn_velocity_1h": 1,
            "is_night": 1,
            "net_cluster_txn_velocity_15m": 0,
            "net_device_txn_velocity_1h": 0,
            "net_ip_txn_velocity_1h": 0,
            "net_beneficiary_inflow_sum_24h": 0.0,
            "net_neighbor_max_prior_risk": 15.0
        }
        decision = self.engine.evaluate_transaction(txn)
        self.assertGreaterEqual(decision.risk_score, 40.0)
        self.assertLess(decision.risk_score, 75.0)
        self.assertEqual(decision.recommended_action, RecommendedAction.REVIEW)
        self.assertEqual(decision.risk_level, RiskLevel.HIGH)

    def test_03_clearly_coordinated_fraud_ring_hold(self):
        """Test 3: Clearly coordinated high-risk ring transaction triggers HOLD."""
        txn = {
            "transaction_id": "TXN_TEST_003",
            "amount": 9800.0,
            "user_avg_amount": 1500.0,
            "amount_to_avg_ratio": 6.5,
            "account_age_days": 12,
            "user_risk_score_prior": 15.0,
            "user_txn_velocity_1h": 3,
            "is_night": 0,
            "net_cluster_txn_velocity_15m": 4,  # Severe flash burst
            "net_device_txn_velocity_1h": 3,
            "net_ip_txn_velocity_1h": 4,
            "net_beneficiary_inflow_sum_24h": 22000.0,
            "net_beneficiary_unique_payers_24h": 5,
            "net_neighbor_max_prior_risk": 78.0,
            "net_device_unique_users_hist": 4,
            "net_ip_unique_users_hist": 6
        }
        decision = self.engine.evaluate_transaction(txn)
        self.assertGreaterEqual(decision.risk_score, 75.0)
        self.assertEqual(decision.recommended_action, RecommendedAction.HOLD)
        self.assertEqual(decision.risk_level, RiskLevel.CRITICAL)

    def test_04_missing_device_handled_safely(self):
        """Test 4: Missing device_id field does not crash and processes safely."""
        txn = {
            "transaction_id": "TXN_TEST_004",
            "amount": 500.0,
            "ip_address": "49.36.12.44",
            "user_avg_amount": 500.0
        }
        decision = self.engine.evaluate_transaction(txn)
        self.assertIsInstance(decision.risk_score, float)
        self.assertIn(decision.recommended_action, [RecommendedAction.ALLOW, RecommendedAction.REVIEW])

    def test_05_missing_ip_handled_safely(self):
        """Test 5: Missing ip_address field does not crash and processes safely."""
        txn = {
            "transaction_id": "TXN_TEST_005",
            "amount": 500.0,
            "device_id": "DEV_000123",
            "user_avg_amount": 500.0
        }
        decision = self.engine.evaluate_transaction(txn)
        self.assertIsInstance(decision.risk_score, float)

    def test_06_missing_beneficiary_handled_safely(self):
        """Test 6: Missing beneficiary (standard merchant txn) handled cleanly."""
        txn = {
            "transaction_id": "TXN_TEST_006",
            "amount": 500.0,
            "merchant_id": "MERCH_00001",
            "beneficiary_id": ""
        }
        decision = self.engine.evaluate_transaction(txn)
        self.assertEqual(decision.evidence.beneficiary_inflow_24h, 0.0)

    def test_07_ml_model_unavailable_fallback(self):
        """Test 7: When ML model is unavailable, rule engine fails safe to deterministic fallback."""
        txn = {
            "transaction_id": "TXN_TEST_007",
            "amount": 450.0,
            "user_avg_amount": 500.0,
            "net_cluster_txn_velocity_15m": 0,
            "net_neighbor_max_prior_risk": 5.0
        }
        decision = self.engine.evaluate_transaction(txn, force_ml_failure=True)
        self.assertIn("ml", str(decision.fallback_status))
        self.assertEqual(decision.recommended_action, RecommendedAction.ALLOW)

    def test_08_network_features_unavailable_degraded_fallback(self):
        """Test 8: When network features are unavailable, pipeline falls back to transaction signals."""
        txn = {
            "transaction_id": "TXN_TEST_008",
            "amount": 450.0,
            "user_avg_amount": 500.0
        }
        decision = self.engine.evaluate_transaction(txn, force_network_failure=True)
        self.assertEqual(decision.fallback_status, "network_degraded")
        self.assertIsInstance(decision.risk_score, float)

    def test_09_signal_disagreement_guardrail_applied(self):
        """Test 9: Conflicting signals (e.g. high network risk vs low single txn risk) triggers REVIEW guardrail."""
        # Simulated transaction where single features look innocent, but network has high coordination
        txn = {
            "transaction_id": "TXN_TEST_009",
            "amount": 350.0,
            "user_avg_amount": 400.0,
            "amount_to_avg_ratio": 0.9,
            "account_age_days": 300,
            "user_risk_score_prior": 5.0,
            "net_cluster_txn_velocity_15m": 3,
            "net_ip_txn_velocity_1h": 4,
            "net_neighbor_max_prior_risk": 82.0
        }
        decision = self.engine.evaluate_transaction(txn)
        # Should not be blindly ALLOWed because network risk is severe
        self.assertIn(decision.recommended_action, [RecommendedAction.REVIEW, RecommendedAction.HOLD])
        self.assertGreaterEqual(decision.risk_score, 40.0)

    def test_10_invalid_input_rejected_safely(self):
        """Test 10: Negative amount or invalid payload triggers safe validation rejection without crashing."""
        txn = {
            "transaction_id": "TXN_TEST_010",
            "amount": -500.0
        }
        decision = self.engine.evaluate_transaction(txn)
        self.assertEqual(decision.fallback_status, "invalid_input_rejected")
        self.assertEqual(decision.recommended_action, RecommendedAction.REVIEW)

    def test_11_score_bounded_between_0_and_100(self):
        """Test 11: All risk scores and sub-scores are guaranteed bounded in [0, 100]."""
        # Test extreme inputs
        txn_extreme = {
            "transaction_id": "TXN_TEST_011",
            "amount": 1000000.0,
            "amount_to_avg_ratio": 1000.0,
            "user_txn_velocity_1h": 100,
            "net_cluster_txn_velocity_15m": 100,
            "net_beneficiary_inflow_sum_24h": 1000000.0
        }
        decision = self.engine.evaluate_transaction(txn_extreme)
        self.assertGreaterEqual(decision.risk_score, 0.0)
        self.assertLessEqual(decision.risk_score, 100.0)
        self.assertGreaterEqual(decision.sub_scores.network_score, 0.0)
        self.assertLessEqual(decision.sub_scores.network_score, 100.0)

    def test_12_deterministic_reproducibility(self):
        """Test 12: Identical inputs produce strictly identical scores, actions, and audit records."""
        txn = {
            "transaction_id": "TXN_TEST_012",
            "amount": 2500.0,
            "user_avg_amount": 1000.0,
            "amount_to_avg_ratio": 2.5,
            "net_cluster_txn_velocity_15m": 1,
            "net_device_txn_velocity_1h": 1
        }
        dec1 = self.engine.evaluate_transaction(txn)
        dec2 = self.engine.evaluate_transaction(txn)
        self.assertEqual(dec1.risk_score, dec2.risk_score)
        self.assertEqual(dec1.recommended_action, dec2.recommended_action)
        self.assertEqual(dec1.risk_level, dec2.risk_level)
        self.assertEqual(dec1.confidence, dec2.confidence)
        self.assertEqual(dec1.sub_scores, dec2.sub_scores)


if __name__ == "__main__":
    unittest.main()
