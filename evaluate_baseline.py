"""
Detailed Evaluation & Breakdown of Transaction-Only Baseline Model by Archetype.
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon

Demonstrates the structural limitations of transaction-only detection when facing coordinated rings.
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
import xgboost as xgb

import config
from feature_engineering import extract_transaction_features, FEATURE_COLUMNS
from train_baseline import split_temporal_dataset, MODEL_SAVE_PATH, METRICS_SAVE_PATH


def analyze_baseline_by_archetype():
    print("=" * 80)
    print("TRANSACTION-ONLY BASELINE: PER-ARCHETYPE DETECTION ANALYSIS")
    print("=" * 80)
    
    # 1. Load Data & Features
    raw_df = pd.read_csv(config.OUTPUT_FILE)
    X_df, df_enriched = extract_transaction_features(raw_df)
    
    # 2. Split (Held-out Test set is the last 20%)
    _, _, _, _, X_test, raw_test = split_temporal_dataset(X_df, df_enriched)
    
    # 3. Load Model and Saved Threshold
    if not MODEL_SAVE_PATH.exists() or not METRICS_SAVE_PATH.exists():
        print("Model or metrics not found. Run train_baseline.py first.")
        return
        
    model = xgb.XGBClassifier()
    model.load_model(str(MODEL_SAVE_PATH))
    
    with open(METRICS_SAVE_PATH, "r") as f:
        metrics = json.load(f)
    best_threshold = metrics["test_metrics"]["threshold"]
    
    # 4. Generate Predictions
    test_probs = model.predict_proba(X_test)[:, 1]
    raw_test = raw_test.copy()
    raw_test["pred_prob"] = test_probs
    raw_test["pred_label"] = (test_probs >= best_threshold).astype(int)
    
    # 5. Breakdown by Archetype on Held-out Test Set
    print(f"\n[PER-ARCHETYPE DETECTION PERFORMANCE ON HELD-OUT TEST (Threshold = {best_threshold:.2f})]")
    print(f"{'Archetype':<30} | {'Total':>6} | {'Detected':>8} | {'Missed':>6} | {'Recall (%)':>10}")
    print("-" * 72)
    
    archetypes = raw_test["archetype"].unique()
    for arch in sorted(archetypes):
        subset = raw_test[raw_test["archetype"] == arch]
        total = len(subset)
        detected = (subset["pred_label"] == 1).sum()
        missed = total - detected
        recall = (detected / total) * 100
        
        # If it's legitimate, detected means False Positive!
        if "legitimate" in arch:
            print(f"{arch:<30} | {total:>6} | {detected:>8} | {missed:>6} | {'FPR: ' + f'{recall:.2f}%':>10}")
        else:
            print(f"{arch:<30} | {total:>6} | {detected:>8} | {missed:>6} | {recall:>9.2f}%")
            
    print("-" * 72)
    
    # Ring-Level Detection Rate (What % of Rings in Test had >=50% members caught?)
    test_rings = raw_test[raw_test["ring_id"].fillna("") != ""]
    if len(test_rings) > 0:
        ring_groups = test_rings.groupby("ring_id")
        total_test_rings = test_rings["ring_id"].nunique()
        caught_rings = 0
        
        for r_id, group in ring_groups:
            ring_recall = group["pred_label"].mean()
            if ring_recall >= 0.50:
                caught_rings += 1
                
        print(f"\n[FRAUD-RING DETECTION COVERAGE (>=50% members caught)]")
        print(f"  * Total Fraud Rings in Test Set: {total_test_rings}")
        print(f"  * Rings Caught by Baseline:     {caught_rings} / {total_test_rings} ({caught_rings/total_test_rings*100:.1f}%)")
        print(f"    => Demonstrates why transaction-only models miss coordinated rings without network intelligence.")


if __name__ == "__main__":
    analyze_baseline_by_archetype()
