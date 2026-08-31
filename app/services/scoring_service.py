from fastapi import HTTPException
from app.services.feature_service import prepare_features
from risk_engine import RiskEngine
from app.services.evidence_builder import build_structured_evidence
from app.services.explanation_generator import deterministic_explanation
import os
import json
import requests

# Initialize a singleton RiskEngine instance at import time for efficiency
risk_engine = RiskEngine()

def _call_llm(explanation_payload: dict) -> dict:
    """Call an external LLM to generate a grounded explanation.
    The LLM is optional – if the required environment variables are missing or the
    request fails, the function returns an empty dict, triggering the deterministic
    fallback.
    """
    api_key = os.getenv("EXPLANATION_LLM_API_KEY")
    endpoint = os.getenv("EXPLANATION_LLM_ENDPOINT", "https://api.example.com/v1/chat/completions")
    if not api_key:
        return {}
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    system_prompt = (
        "You are an explanation generator. Do NOT modify the risk decision. "
        "Explain only the supplied evidence. Do not invent facts. If evidence is insufficient, say so."
    )
    user_prompt = json.dumps({
        "risk_score": explanation_payload["risk_score"],
        "risk_level": explanation_payload["risk_level"],
        "recommended_action": explanation_payload["recommended_action"],
        "evidence": explanation_payload["evidence"],
    })
    payload = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
        "temperature": 0.0,
        "max_tokens": 500,
    }
    try:
        resp = requests.post(endpoint, headers=headers, json=payload, timeout=5)
        resp.raise_for_status()
        llm_output = resp.json()
        content = llm_output.get("choices", [{}])[0].get("message", {}).get("content", "")
        return json.loads(content)
    except Exception:
        return {}

def _validate_llm_output(llm_resp: dict, original_payload: dict) -> dict:
    """Light validation – ensure required keys exist and no decision fields are altered."""
    required_keys = {"summary", "reasons", "source"}
    # The LLM response must contain exactly the required keys and no others.
    if not isinstance(llm_resp, dict) or not required_keys.issubset(set(llm_resp.keys())):
        return {}
    # Reject any extra unsupported fields.
    extra_keys = set(llm_resp.keys()) - required_keys
    if extra_keys:
        return {}
    # Ensure LLM did not modify decision fields
    for field in ("risk_score", "risk_level", "recommended_action"):
        if llm_resp.get(field) not in (None, original_payload.get(field)):
            return {}
    return llm_resp

def score_transaction(request_dict: dict):
    """Score a transaction, attach structured evidence and an explanation.
    The deterministic explanation is always produced; an optional LLM may replace it.
    """
    # Prepare combined feature vector (transaction + network)
    try:
        combined_features = prepare_features(request_dict)
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))

    decision = risk_engine.evaluate_transaction(request_dict, network_features=combined_features)

    # Build structured evidence from the decision
    evidence = build_structured_evidence(decision)

    # Deterministic explanation fallback
    deterministic_resp = deterministic_explanation(evidence)
    deterministic_resp["source"] = "deterministic"

    # Payload for LLM (excluding mutable decision fields)
    llm_payload = {
        "risk_score": decision.risk_score,
        "risk_level": decision.risk_level.value,
        "recommended_action": decision.recommended_action.value,
        "evidence": evidence,
    }
    llm_raw = _call_llm(llm_payload)
    llm_validated = _validate_llm_output(llm_raw, llm_payload)
    explanation = llm_validated if llm_validated else deterministic_resp

    result = decision.to_dict()
    result["evidence"] = evidence
    result["explanation"] = explanation
    return result

