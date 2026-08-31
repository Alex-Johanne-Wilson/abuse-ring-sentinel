from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

class TransactionRequest(BaseModel):
    transaction_id: str = Field(..., description="Unique transaction identifier")
    user_id: str = Field(..., description="User initiating the transaction")
    merchant_id: str = Field(..., description="Merchant receiving the payment")
    amount: float = Field(..., gt=0, description="Transaction amount in INR")
    timestamp: int = Field(..., description="Unix epoch seconds of the transaction")
    device_id: Optional[str] = Field(None, description="Device identifier (if available)")
    ip_address: Optional[str] = Field(None, description="IP address of the request (if available)")
    payment_method: Optional[str] = Field(None, description="Payment method code, e.g., UPI, CARD")
    beneficiary_id: Optional[str] = Field(None, description="Beneficiary account identifier (for transfers)")
    location: Optional[str] = Field(None, description="Geo location string or city name")
    account_age_days: Optional[int] = Field(None, ge=0, description="Age of user's account in days")
    transaction_frequency: Optional[int] = Field(None, ge=0, description="Number of transactions by user in last 24h")
    class Config:
        extra = "forbid"

    # Additional behavioral fields can be added as needed

class ScoreResponse(BaseModel):
    transaction_id: str
    risk_score: float
    risk_level: str
    recommended_action: str
    model_probability: Optional[float] = None
    confidence: Optional[float] = None
    key_signals: Optional[List[str]] = None
    evidence: Optional[Dict[str, Any]] = None
    guardrail: Optional[str] = None
    engine_version: str = "v1.0"
    # New fields for explanation layer
    explanation: Optional[Dict[str, Any]] = None
    # Optional human‑readable summary (legacy) – keep for backward compatibility
    summary: Optional[str] = None
