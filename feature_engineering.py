"""
Feature Engineering for Transaction-Only Baseline Model.
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon

Extracts ONLY transaction-level, behavioral history, temporal, and user-level velocity features.
STRICT RULE: NO entity-sharing, graph, community, or network features allowed in this baseline.
"""

from typing import List, Tuple
import numpy as np
import pandas as pd


TOP_LOCATIONS = [
    "Mumbai", "Bengaluru", "Delhi NCR", "Hyderabad", "Pune", 
    "Chennai", "Kolkata"
]

FEATURE_COLUMNS: List[str] = [
    # 1. Transaction-level Features
    "amount",
    "amount_log",
    "is_p2p",
    
    # 2. User Behavioral History Baselines
    "account_age_days",
    "user_avg_amount",
    "amount_to_avg_ratio",
    "amount_diff_from_avg",
    "user_txn_count",
    "user_risk_score_prior",
    
    # 3. Temporal Features
    "hour_of_day",
    "is_night",
    "day_of_week",
    "is_weekend",
    
    # 4. Point-in-Time Rolling Behavioral Recency/Velocity (Individual User Only)
    "user_time_since_prev_txn_sec",
    "user_txn_velocity_1h",
    "user_txn_velocity_24h",
    "user_amount_sum_24h",
    
    # 5. One-Hot Encoded Payment Methods
    "payment_method_UPI",
    "payment_method_CREDIT_CARD",
    "payment_method_DEBIT_CARD",
    "payment_method_NET_BANKING",
    "payment_method_WALLET",
    
    # 6. One-Hot Encoded Locations
    "loc_Mumbai",
    "loc_Bengaluru",
    "loc_Delhi NCR",
    "loc_Hyderabad",
    "loc_Pune",
    "loc_Chennai",
    "loc_Kolkata",
    "loc_Other"
]


def extract_transaction_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extracts purely transaction-level, behavioral, and temporal features point-in-time.
    Ensures zero cross-user network leakage.
    """
    print("Extracting transaction-only features...")
    df = df.copy()
    
    # Ensure chronological sorting
    if "dt" not in df.columns:
        df["dt"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("dt").reset_index(drop=True)
    
    # 1. Transaction-level features
    df["amount_log"] = np.log1p(df["amount"])
    df["is_p2p"] = (df["beneficiary_id"].fillna("").astype(str).str.len() > 0).astype(int)
    
    # 2. Behavioral comparison features
    df["amount_to_avg_ratio"] = df["amount"] / (df["user_avg_amount"] + 1e-5)
    df["amount_diff_from_avg"] = df["amount"] - df["user_avg_amount"]
    
    # 3. Temporal features
    df["hour_of_day"] = df["dt"].dt.hour
    df["is_night"] = (df["hour_of_day"] < 6).astype(int)
    df["day_of_week"] = df["dt"].dt.dayofweek
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
    
    # 4. Point-in-time rolling behavioral features (User-only, no cross-user network)
    # Track point-in-time user timestamps and amounts
    timestamps_sec = df["dt"].astype("int64") // 10**9
    
    user_time_since_prev = []
    user_vel_1h = []
    user_vel_24h = []
    user_sum_24h = []
    
    # State tracking dictionary per user: stores list of (timestamp_sec, amount)
    user_history = {}
    
    for idx, row in df.iterrows():
        u_id = row["user_id"]
        t_now = timestamps_sec[idx]
        amt = row["amount"]
        
        if u_id not in user_history:
            user_history[u_id] = []
            user_time_since_prev.append(86400.0 * 30.0) # default 30 days if first transaction
            user_vel_1h.append(0)
            user_vel_24h.append(0)
            user_sum_24h.append(0.0)
        else:
            hist = user_history[u_id]
            # Time since previous transaction
            prev_t, _ = hist[-1]
            time_diff = max(0.0, float(t_now - prev_t))
            user_time_since_prev.append(time_diff)
            
            # Count in last 1 hour (3600 sec)
            count_1h = sum(1 for (t, a) in hist if t_now - t <= 3600)
            user_vel_1h.append(count_1h)
            
            # Count and sum in last 24 hours (86400 sec)
            txns_24h = [(t, a) for (t, a) in hist if t_now - t <= 86400]
            user_vel_24h.append(len(txns_24h))
            user_sum_24h.append(sum(a for (t, a) in txns_24h))
            
        user_history[u_id].append((t_now, amt))
        
    df["user_time_since_prev_txn_sec"] = user_time_since_prev
    df["user_txn_velocity_1h"] = user_vel_1h
    df["user_txn_velocity_24h"] = user_vel_24h
    df["user_amount_sum_24h"] = user_sum_24h
    
    # 5. Payment method one-hot encoding
    for pm in ["UPI", "CREDIT_CARD", "DEBIT_CARD", "NET_BANKING", "WALLET"]:
        df[f"payment_method_{pm}"] = (df["payment_method"] == pm).astype(int)
        
    # 6. Location one-hot encoding
    for loc in TOP_LOCATIONS:
        df[f"loc_{loc}"] = (df["location"] == loc).astype(int)
    df["loc_Other"] = (~df["location"].isin(TOP_LOCATIONS)).astype(int)
    
    # Ensure all required features are present
    feature_df = df[FEATURE_COLUMNS].copy()
    print(f"Extracted {len(FEATURE_COLUMNS)} transaction-only features for {len(df):,} transactions.")
    return feature_df, df
