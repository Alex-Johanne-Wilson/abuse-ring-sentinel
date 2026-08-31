import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.services.scoring_service import score_transaction
from app.schemas import ScoreResponse, TransactionRequest
from app.services.dependencies import load_network_state

app = FastAPI(title="Razorpay Fraud Risk Scoring API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    """Health endpoint verifies that the required network state file is present.
    Returns status ok if the dependency loads, otherwise reports unavailable.
    """
    try:
        load_network_state()
        return {"status": "ok"}
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))


@app.get("/model-info")
def model_info():
    """Expose minimal model metadata for the demo."""
    return {
        "model": "network_aware_xgboost",
        "engine_version": "v1.0",
        "features": 55,
    }

@app.post("/score", response_model=ScoreResponse)
def score(request: TransactionRequest):
    """Score a single transaction and return a deterministic risk decision."""
    result = score_transaction(request.dict())
    return result

if __name__ == "__main__":
    # Run with: python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
