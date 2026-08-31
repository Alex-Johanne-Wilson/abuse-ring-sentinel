"""
Training and Validation Pipeline for Network-Aware Model (Model B).
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon

Trains an XGBoost classifier combining 30 transaction features + 25 point-in-time network features.
Threshold tuning is performed strictly on the validation set.
"""

import json
from pathlib import Path
from typing import Dict, Any, Tuple
import numpy as np
import pandas as pd
import xgboost as xgb

import config
from feature_engineering import FEATURE_COLUMNS as BASELINE_FEATURE_COLUMNS
from network_features import NETWORK_FEATURE_COLUMNS
from train_baseline import split_temporal_dataset, find_optimal_threshold, evaluate_split


# Combined 55 Features for Network-Aware Model
COMBINED_FEATURE_COLUMNS = BASELINE_FEATURE_COLUMNS + NETWORK_FEATURE_COLUMNS

# Directories & Output Paths
MODELS_DIR = config.BASE_DIR / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
NETWORK_MODEL_SAVE_PATH = MODELS_DIR / "network_xgboost.json"
NETWORK_METRICS_SAVE_PATH = MODELS_DIR / "network_metrics.json"


def train_network_model() -> Tuple[xgb.XGBClassifier, float, Dict[str, Any]]:
    print("=" * 80)
    print("PHASE 4: TRAINING NETWORK-AWARE MODEL (XGBOOST - 55 FEATURES)")
    print("=" * 80)
    
    # 1. Load Enriched Dataset
    enriched_file = config.DATA_DIR / "enriched_payment_data.csv"
    if not enriched_file.exists():
        raise FileNotFoundError(f"Enriched dataset not found at {enriched_file}. Run Phase 3 build_network.py first.")
        
    df = pd.read_csv(enriched_file)
    print(f"Loaded enriched dataset: {len(df):,} transactions.")
    
    # Verify all 55 features exist
    for col in COMBINED_FEATURE_COLUMNS:
        if col not in df.columns:
            raise KeyError(f"Feature column '{col}' missing from enriched dataset!")
    print(f"Verified all 55 features: 30 baseline features + 25 point-in-time network features.")
    
    feature_df = df[COMBINED_FEATURE_COLUMNS].copy()
    
    # 2. Strict Temporal Split (60% Train, 20% Val, 20% Held-Out Test)
    X_train, raw_train, X_val, raw_val, X_test, raw_test = split_temporal_dataset(feature_df, df)
    
    y_train = raw_train["is_fraud"].values
    y_val = raw_val["is_fraud"].values
    y_test = raw_test["is_fraud"].values
    
    print("\n[TEMPORAL SPLIT]")
    print(f"  * Train Set (60%):      {len(X_train):>6,} txns | Fraud: {y_train.sum():>4} ({y_train.mean()*100:.2f}%)")
    print(f"  * Validation Set (20%): {len(X_val):>6,} txns | Fraud: {y_val.sum():>4} ({y_val.mean()*100:.2f}%)")
    print(f"  * Held-Out Test (20%):  {len(X_test):>6,} txns | Fraud: {y_test.sum():>4} ({y_test.mean()*100:.2f}%)")
    
    # 3. Train Model B (same hyperparameters as baseline for fair comparison)
    neg_count = np.sum(y_train == 0)
    pos_count = np.sum(y_train == 1)
    scale_pos = float(neg_count / max(1, pos_count))
    
    print("\nTraining Network-Aware XGBoost Classifier...")
    model_b = xgb.XGBClassifier(
        n_estimators=180,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        scale_pos_weight=scale_pos,
        eval_metric="aucpr",
        random_state=config.DEFAULT_RANDOM_SEED,
        tree_method="hist"
    )
    
    model_b.fit(
        X_train, y_train,
        eval_set=[(X_val, y_val)],
        verbose=False
    )
    
    # Save Model
    model_b.save_model(str(NETWORK_MODEL_SAVE_PATH))
    print(f"Saved trained network model to {NETWORK_MODEL_SAVE_PATH}")
    
    # 4. Threshold Selection on Validation Set Only
    print("\nTuning decision threshold on VALIDATION SET...")
    val_probs = model_b.predict_proba(X_val)[:, 1]
    best_t, val_f1, val_p, val_r = find_optimal_threshold(y_val, val_probs)
    print(f"  * Selected Optimal Threshold (T_B*): {best_t:.2f}")
    print(f"  * Validation F1-Score:               {val_f1:.4f} (Precision: {val_p:.4f}, Recall: {val_r:.4f})")
    
    # 5. Evaluate on Held-Out Test Set
    test_probs = model_b.predict_proba(X_test)[:, 1]
    test_metrics = evaluate_split(
        y_true=y_test,
        y_probs=test_probs,
        threshold=best_t,
        amounts=raw_test["amount"].values,
        split_name="Held-Out Test (Network-Aware)"
    )
    
    # Feature Importances
    importances = model_b.feature_importances_
    feat_imp = sorted(zip(COMBINED_FEATURE_COLUMNS, importances), key=lambda x: x[1], reverse=True)
    
    results = {
        "model_name": "Model B (Network-Aware)",
        "features_used": COMBINED_FEATURE_COLUMNS,
        "optimal_threshold": best_t,
        "validation_f1": val_f1,
        "test_metrics": test_metrics,
        "feature_importances": {k: float(v) for k, v in feat_imp}
    }
    
    with open(NETWORK_METRICS_SAVE_PATH, "w") as f:
        json.dump(results, f, indent=2)
        
    return model_b, best_t, results


if __name__ == "__main__":
    train_network_model()
