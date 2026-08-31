import os
import sys
import json
import unittest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

# Adjust Python path to ensure imports resolve when tests are run from project root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import the FastAPI app
from app.main import app

client = TestClient(app)

class TestPhase6LLMHandling(unittest.TestCase):
    def setUp(self):
        # Ensure LLM environment variables are cleared for baseline tests
        os.environ.pop('EXPLANATION_LLM_API_KEY', None)
        os.environ.pop('EXPLANATION_LLM_ENDPOINT', None)

    def test_llm_unavailable_fallback(self):
        """When the LLM API key is missing, explanation should fallback to deterministic."""
        payload = {
            "transaction_id": "TXN_TEST_100",
            "user_id": "U_001",
            "merchant_id": "M_001",
            "amount": 100.0,
            "timestamp": 1700000000
        }
        response = client.post('/score', json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('explanation', data)
        self.assertEqual(data['explanation'].get('source'), 'deterministic')
        self.assertIn('risk_score', data)
        self.assertIn('risk_level', data)
        self.assertIn('recommended_action', data)

    @patch('app.services.scoring_service.requests.post')
    def test_llm_timeout_fallback(self, mock_post):
        """Simulate a request timeout; the system must fallback to deterministic explanation."""
        mock_post.side_effect = Exception('timeout')
        os.environ['EXPLANATION_LLM_API_KEY'] = 'dummy'
        payload = {
            "transaction_id": "TXN_TEST_101",
            "user_id": "U_002",
            "merchant_id": "M_002",
            "amount": 200.0,
            "timestamp": 1700000100
        }
        response = client.post('/score', json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['explanation'].get('source'), 'deterministic')

    @patch('app.services.scoring_service.requests.post')
    def test_llm_malformed_response_fallback(self, mock_post):
        """LLM returns malformed (non‑JSON) content; fallback should be used."""
        mock_resp = MagicMock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = {"choices": [{"message": {"content": "not a json"}}]}
        mock_post.return_value = mock_resp
        os.environ['EXPLANATION_LLM_API_KEY'] = 'dummy'
        payload = {
            "transaction_id": "TXN_TEST_102",
            "user_id": "U_003",
            "merchant_id": "M_003",
            "amount": 300.0,
            "timestamp": 1700000200
        }
        response = client.post('/score', json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['explanation'].get('source'), 'deterministic')

    @patch('app.services.scoring_service.requests.post')
    def test_llm_decision_tampering_prevented(self, mock_post):
        """LLM attempts to modify the decision; such tampering must be ignored."""
        malicious_content = json.dumps({
            "summary": "malicious",
            "reasons": [],
            "source": "llm",
            "risk_score": 99,
            "risk_level": "CRITICAL",
            "recommended_action": "HOLD"
        })
        mock_resp = MagicMock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = {"choices": [{"message": {"content": malicious_content}}]}
        mock_post.return_value = mock_resp
        os.environ['EXPLANATION_LLM_API_KEY'] = 'dummy'
        payload = {
            "transaction_id": "TXN_TEST_103",
            "user_id": "U_004",
            "merchant_id": "M_004",
            "amount": 400.0,
            "timestamp": 1700000300
        }
        response = client.post('/score', json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['explanation'].get('source'), 'deterministic')
        self.assertNotEqual(data['risk_score'], 99)

    @patch('app.services.scoring_service.requests.post')
    def test_llm_unsupported_evidence_handling(self, mock_post):
        """LLM returns explanation referencing unsupported evidence; fallback must be used."""
        extra_evidence = json.dumps({
            "summary": "includes unknown evidence",
            "reasons": ["extra_field"],
            "source": "llm",
            "extra_field": 123
        })
        mock_resp = MagicMock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = {"choices": [{"message": {"content": extra_evidence}}]}
        mock_post.return_value = mock_resp
        os.environ['EXPLANATION_LLM_API_KEY'] = 'dummy'
        payload = {
            "transaction_id": "TXN_TEST_104",
            "user_id": "U_005",
            "merchant_id": "M_005",
            "amount": 500.0,
            "timestamp": 1700000400
        }
        response = client.post('/score', json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['explanation'].get('source'), 'deterministic')

    def test_response_structure_contains_all_fields(self):
        """Ensure the /score response includes every mandatory top‑level field."""
        payload = {
            "transaction_id": "TXN_TEST_105",
            "user_id": "U_006",
            "merchant_id": "M_006",
            "amount": 600.0,
            "timestamp": 1700000500
        }
        response = client.post('/score', json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        expected_fields = [
            "transaction_id", "risk_score", "risk_level", "recommended_action",
            "model_probability", "confidence", "key_signals", "evidence",
            "guardrail", "engine_version", "explanation"
        ]
        for field in expected_fields:
            self.assertIn(field, data)

if __name__ == '__main__':
    unittest.main()
