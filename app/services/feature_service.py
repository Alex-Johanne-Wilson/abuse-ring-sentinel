import pandas as pd
from feature_engineering import extract_transaction_features, FEATURE_COLUMNS
from network_features import extract_network_features_streaming
from app.services.dependencies import load_network_state

def prepare_features(request_dict: dict) -> dict:
    """Prepare the combined 55‑feature vector for a single transaction.
    Returns a dict mapping feature names to values, ready for model inference.
    """
    # Convert request dict to a one‑row DataFrame expected by the feature extractors
    txn_df = pd.DataFrame([request_dict])

    # Missing columns are filled with a generic 0 (numeric) or empty string for categorical.
    for col in FEATURE_COLUMNS:
        if col not in txn_df.columns:
            # Determine a sensible placeholder: most columns are numeric; one‑hot columns are int.
            txn_df[col] = 0

    # Ensure required historical columns exist; provide neutral defaults
    # Basic defaults for known columns
    basic_defaults = {
        "user_avg_amount": 0.0,
        "beneficiary_id": None,
        "payment_method": None,
        "location": None,
        "account_age_days": 0,
        "user_txn_count": 0,
        "user_risk_score_prior": 0.0,
    }
    for col, default in basic_defaults.items():
        if col not in txn_df.columns:
            txn_df[col] = default
    txn_df = txn_df.fillna(0)

    # Transaction‑only baseline features
    txn_features_df, _ = extract_transaction_features(txn_df)
    txn_features = txn_features_df.iloc[0].to_dict()

    # Load network state; propagate FileNotFoundError to caller for 503 handling
    try:
        net_state = load_network_state()
    except FileNotFoundError:
        raise

    # Compute network features using the streaming extractor
    net_feat_df, _ = extract_network_features_streaming(txn_df)
    net_features = net_feat_df.iloc[0].to_dict()

    # Merge – network features overwrite any overlapping keys (there should be none).
    combined = {**txn_features, **net_features}
    return combined
