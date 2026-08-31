"""
Phase 3 Execution Runner: Network Construction & Feature Engineering Pipeline.
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon
"""

import time
from pathlib import Path
import pandas as pd

import config
from network_builder import PaymentNetworkBuilder
from network_features import extract_network_features_streaming, NETWORK_FEATURE_COLUMNS
from validate_network_features import validate_network_system


NETWORK_FEATURES_FILE = config.DATA_DIR / "network_features.csv"
ENRICHED_DATASET_FILE = config.DATA_DIR / "enriched_payment_data.csv"


def main():
    print("=" * 80)
    print("STARTING PHASE 3: NETWORK CONSTRUCTION & POINT-IN-TIME FEATURE EXTRACTION")
    print("=" * 80)
    start_time = time.time()
    
    # 1. Load Raw Dataset
    raw_df = pd.read_csv(config.OUTPUT_FILE)
    print(f"Loaded dataset from {config.OUTPUT_FILE} ({len(raw_df):,} transactions)")
    
    # 2. Extract 30 Transaction Baseline Features
    from feature_engineering import extract_transaction_features
    base_feat_df, df_with_base = extract_transaction_features(raw_df)
    
    # 3. Build Heterogeneous Payment Graph & Projected User Network
    builder = PaymentNetworkBuilder()
    builder.build_from_dataframe(raw_df)
    
    # 4. Extract 25 Point-in-Time Streaming Network Features
    net_feat_df, _ = extract_network_features_streaming(raw_df)
    
    # 5. Merge all features into enriched dataset
    enriched_df = pd.concat([df_with_base, net_feat_df], axis=1)
    
    # 6. Save Network Features & Enriched Dataset
    net_feat_df.to_csv(NETWORK_FEATURES_FILE, index=False)
    print(f"Saved {len(NETWORK_FEATURE_COLUMNS)} network features to {NETWORK_FEATURES_FILE}")
    
    enriched_df.to_csv(ENRICHED_DATASET_FILE, index=False)
    print(f"Saved enriched dataset with all 55 features to {ENRICHED_DATASET_FILE}")
    
    elapsed = time.time() - start_time
    print(f"\nPhase 3 execution completed in {elapsed:.2f} seconds.")
    
    # 5. Run Complete Validation Suite
    validate_network_system(raw_df, net_feat_df, builder)


if __name__ == "__main__":
    main()
