"""
Training and Evaluation Pipeline for Transaction-Only Baseline Model (XGBoost).
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon

Implements strict temporal leakage-safe train/val/test methodology.
Tuning is performed ONLY on the validation set; held-out test set is evaluated once.
"""

import json
from pathlib import Path
from typing import Dict, Any, Tuple
import numpy as np
import pandas as pd
from sklearn.metrics import (
    precision_score, recall_score, f1_score, roc_auc_score, 
    average_precision_score, confusion_matrix
)
import xgboost as xgb

import config
from feature_engineering import extract_transaction_features, FEATURE_COLUMNS


# Directories
MODELS_DIR = config.BASE_DIR / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
MODEL_SAVE_PATH = MODELS_DIR / "baseline_xgboost.json"
METRICS_SAVE_PATH = MODELS_DIR / "baseline_metrics.json"

# Cost Model Assumptions (Fintech Standard)
REVIEW_COST_PER_TXN = 150.0   # Operational manual review cost in INR per flagged transaction
FRICTION_GMV_PENALTY_RATE = 0.015  # 1.5% churn/friction impact on mistakenly held legitimate GMV


def split_temporal_dataset(
    feature_df: pd.DataFrame, 
    raw_df: pd.DataFrame, 
    train_ratio: float = 0.60, 
    val_ratio: float = 0.20
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Strict temporal split:
    - Train: First 60%
    - Validation: Middle 20%
    - Test (Held-out): Final 20%
    """
    total_len = len(feature_df)
    train_end = int(total_len * train_ratio)
    val_end = int(total_len * (train_ratio + val_ratio))
    
    X_train = feature_df.iloc[:train_end].copy()
    raw_train = raw_df.iloc[:train_end].copy()
    
    X_val = feature_df.iloc[train_end:val_end].copy()
    raw_val = raw_df.iloc[train_end:val_end].copy()
    
    X_test = feature_df.iloc[val_end:].copy()
    raw_test = raw_df.iloc[val_end:].copy()
    
    return X_train, raw_train, X_val, raw_val, X_test, raw_test


def find_optimal_threshold(y_true: np.ndarray, y_probs: np.ndarray) -> Tuple[float, float, float, float]:
    """
    Sweeps thresholds on validation set to find the threshold that maximizes F1 score.
    Returns: (best_threshold, best_f1, best_precision, best_recall)
    """
    best_t = 0.5
    best_f1 = 0.0
    best_p = 0.0
    best_r = 0.0
    
    for t in np.linspace(0.05, 0.95, 91):
        preds = (y_probs >= t).astype(int)
        p = precision_score(y_true, preds, zero_division=0)
        r = recall_score(y_true, preds, zero_division=0)
        f1 = f1_score(y_true, preds, zero_division=0)
        
        if f1 > best_f1:
            best_f1 = f1
            best_t = t
            best_p = p
            best_r = r
            
    return float(best_t), float(best_f1), float(best_p), float(best_r)


def evaluate_split(
    y_true: np.ndarray, 
    y_probs: np.ndarray, 
    threshold: float, 
    amounts: np.ndarray,
    split_name: str = "Test"
) -> Dict[str, Any]:
    """Evaluates performance metrics and computes financial impact."""
    y_preds = (y_probs >= threshold).astype(int)
    
    # Classification Metrics
    p = float(precision_score(y_true, y_preds, zero_division=0))
    r = float(recall_score(y_true, y_preds, zero_division=0))
    f1 = float(f1_score(y_true, y_preds, zero_division=0))
    roc_auc = float(roc_auc_score(y_true, y_probs))
    pr_auc = float(average_precision_score(y_true, y_probs))
    
    tn, fp, fn, tp = confusion_matrix(y_true, y_preds).ravel()
    fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
    
    # Financial Impact & Value Protected
    total_fraud_value = float(np.sum(amounts[y_true == 1]))
    total_legit_value = float(np.sum(amounts[y_true == 0]))
    
    fraud_detected_val = float(np.sum(amounts[(y_true == 1) & (y_preds == 1)]))
    fraud_missed_val = float(np.sum(amounts[(y_true == 1) & (y_preds == 0)]))
    legit_flagged_val = float(np.sum(amounts[(y_true == 0) & (y_preds == 1)]))
    
    # Cost Model
    op_review_cost = float(fp * REVIEW_COST_PER_TXN)
    friction_cost = float(legit_flagged_val * FRICTION_GMV_PENALTY_RATE)
    total_fp_cost = float(op_review_cost + friction_cost)
    net_benefit = float(fraud_detected_val - total_fp_cost)
    
    results = {
        "split_name": split_name,
        "sample_count": len(y_true),
        "fraud_count": int(np.sum(y_true == 1)),
        "legit_count": int(np.sum(y_true == 0)),
        "threshold": float(threshold),
        "precision": p,
        "recall": r,
        "f1_score": f1,
        "roc_auc": roc_auc,
        "pr_auc": pr_auc,
        "false_positive_rate": fpr,
        "confusion_matrix": {
            "TN": int(tn),
            "FP": int(fp),
            "FN": int(fn),
            "TP": int(tp)
        },
        "financial_impact": {
            "total_fraud_volume_inr": total_fraud_value,
            "fraud_detected_volume_inr": fraud_detected_val,
            "fraud_missed_volume_inr": fraud_missed_val,
            "fraud_detection_rate_by_value": fraud_detected_val / (total_fraud_value + 1e-5),
            "total_legit_volume_inr": total_legit_value,
            "legit_incorrectly_held_volume_inr": legit_flagged_val,
            "operational_review_cost_inr": op_review_cost,
            "customer_friction_cost_inr": friction_cost,
            "total_false_positive_cost_inr": total_fp_cost,
            "net_financial_benefit_inr": net_benefit
        }
    }
    return results


def train_and_evaluate_baseline() -> Dict[str, Any]:
    print("=" * 80)
    print("PHASE 2: TRAINING TRANSACTION-ONLY BASELINE MODEL (XGBOOST)")
    print("=" * 80)
    
    # 1. Load Data
    data_path = config.OUTPUT_FILE
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset not found at {data_path}. Run Phase 1 generator first.")
        
    raw_df = pd.read_csv(data_path)
    print(f"Loaded dataset: {len(raw_df):,} transactions.")
    
    # 2. Extract Features
    X_df, df_enriched = extract_transaction_features(raw_df)
    
    # 3. Temporal Split
    X_train, raw_train, X_val, raw_val, X_test, raw_test = split_temporal_dataset(X_df, df_enriched)
    
    y_train = raw_train["is_fraud"].values
    y_val = raw_val["is_fraud"].values
    y_test = raw_test["is_fraud"].values
    
    print("\n[TEMPORAL SPLIT BREAKDOWN]")
    print(f"  * Train Set:      {len(X_train):>6,} txns (Dates: {raw_train['timestamp'].min()} -> {raw_train['timestamp'].max()}) | Fraud: {y_train.sum():>4} ({y_train.mean()*100:.2f}%)")
    print(f"  * Validation Set: {len(X_val):>6,} txns (Dates: {raw_val['timestamp'].min()} -> {raw_val['timestamp'].max()}) | Fraud: {y_val.sum():>4} ({y_val.mean()*100:.2f}%)")
    print(f"  * Held-Out Test:  {len(X_test):>6,} txns (Dates: {raw_test['timestamp'].min()} -> {raw_test['timestamp'].max()}) | Fraud: {y_test.sum():>4} ({y_test.mean()*100:.2f}%)")
    
    # Calculate positive weight for class imbalance
    neg_count = np.sum(y_train == 0)
    pos_count = np.sum(y_train == 1)
    scale_pos = float(neg_count / max(1, pos_count))
    
    # 4. Train Model
    print("\nTraining XGBoost Classifier...")
    model = xgb.XGBClassifier(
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
    
    model.fit(
        X_train, y_train,
        eval_set=[(X_val, y_val)],
        verbose=False
    )
    
    # Save Model
    model.save_model(str(MODEL_SAVE_PATH))
    print(f"Saved trained baseline model to {MODEL_SAVE_PATH}")
    
    # 5. Threshold Tuning on VALIDATION SET ONLY
    print("\nTuning decision threshold on VALIDATION SET...")
    val_probs = model.predict_proba(X_val)[:, 1]
    best_threshold, val_f1, val_p, val_r = find_optimal_threshold(y_val, val_probs)
    print(f"  * Selected Optimal Threshold (T*): {best_threshold:.2f}")
    print(f"  * Validation F1-Score:             {val_f1:.4f} (Precision: {val_p:.4f}, Recall: {val_r:.4f})")
    
    val_metrics = evaluate_split(
        y_true=y_val, 
        y_probs=val_probs, 
        threshold=best_threshold, 
        amounts=raw_val["amount"].values, 
        split_name="Validation"
    )
    
    # 6. Evaluation on COMPLETELY HELD-OUT TEST SET
    print("\n" + "=" * 80)
    print("HELD-OUT TEST SET EVALUATION REPORT (FINAL BASELINE RESULTS)")
    print("=" * 80)
    test_probs = model.predict_proba(X_test)[:, 1]
    test_metrics = evaluate_split(
        y_true=y_test, 
        y_probs=test_probs, 
        threshold=best_threshold, 
        amounts=raw_test["amount"].values, 
        split_name="Held-Out Test"
    )
    
    cm = test_metrics["confusion_matrix"]
    fi = test_metrics["financial_impact"]
    
    print("\n[1] CLASSIFICATION PERFORMANCE METRICS")
    print(f"  * Precision:                  {test_metrics['precision']:.4f}")
    print(f"  * Recall:                     {test_metrics['recall']:.4f}")
    print(f"  * F1-Score:                   {test_metrics['f1_score']:.4f}")
    print(f"  * ROC-AUC:                    {test_metrics['roc_auc']:.4f}")
    print(f"  * PR-AUC (Average Precision): {test_metrics['pr_auc']:.4f}")
    print(f"  * False Positive Rate (FPR):  {test_metrics['false_positive_rate']*100:.2f}%")
    
    print("\n[2] CONFUSION MATRIX (Test Set N=5,000)")
    print(f"                  Pred Legit     Pred Fraud")
    print(f"  Actual Legit:   {cm['TN']:>10,}     {cm['FP']:>10,}  (False Positives)")
    print(f"  Actual Fraud:   {cm['FN']:>10,}     {cm['TP']:>10,}  (True Positives)")
    
    print("\n[3] TRANSACTION FRAUD DETECTION BREAKDOWN")
    print(f"  * Total Fraudulent Txns in Test:     {test_metrics['fraud_count']}")
    print(f"  * Fraud Detected (True Positives):   {cm['TP']} / {test_metrics['fraud_count']} ({cm['TP']/test_metrics['fraud_count']*100:.1f}%)")
    print(f"  * Fraud Missed (False Negatives):    {cm['FN']} / {test_metrics['fraud_count']} ({cm['FN']/test_metrics['fraud_count']*100:.1f}%)")
    print(f"  * Legit Flagged (False Positives):   {cm['FP']} / {test_metrics['legit_count']} ({cm['FP']/test_metrics['legit_count']*100:.1f}%)")
    
    print("\n[4] FINANCIAL IMPACT & COST ANALYSIS (INR)")
    print(f"  * Total Fraud Exposure in Test:      INR {fi['total_fraud_volume_inr']:>12,.2f}")
    print(f"  * Fraud Value Protected (Caught):    INR {fi['fraud_detected_volume_inr']:>12,.2f} ({fi['fraud_detection_rate_by_value']*100:.1f}%)")
    print(f"  * Fraud Value Missed (Loss):         INR {fi['fraud_missed_volume_inr']:>12,.2f}")
    print(f"  * Legit Volume Incorrectly Flagged:  INR {fi['legit_incorrectly_held_volume_inr']:>12,.2f}")
    print(f"  * Operational Review Cost (INR 150/txn): INR {fi['operational_review_cost_inr']:>12,.2f}")
    print(f"  * Customer Friction Penalty (1.5%):  INR {fi['customer_friction_cost_inr']:>12,.2f}")
    print(f"  * Total False Positive Cost:         INR {fi['total_false_positive_cost_inr']:>12,.2f}")
    print(f"  * Net Financial Benefit:             INR {fi['net_financial_benefit_inr']:>12,.2f}")
    
    # 7. Feature Importances
    importances = model.feature_importances_
    feat_imp = sorted(zip(FEATURE_COLUMNS, importances), key=lambda x: x[1], reverse=True)
    print("\n[5] TOP 10 MOST IMPORTANT BASELINE FEATURES")
    for feat, imp in feat_imp[:10]:
        print(f"    - {feat:<30}: {imp*100:>5.2f}%")
        
    # Save Metrics Report
    full_report = {
        "features_used": FEATURE_COLUMNS,
        "feature_importances": {k: float(v) for k, v in feat_imp},
        "validation_metrics": val_metrics,
        "test_metrics": test_metrics,
        "cost_assumptions": {
            "review_cost_per_txn_inr": REVIEW_COST_PER_TXN,
            "friction_gmv_penalty_rate": FRICTION_GMV_PENALTY_RATE
        }
    }
    
    with open(METRICS_SAVE_PATH, "w") as f:
        json.dump(full_report, f, indent=2)
    print(f"\nSaved full evaluation metrics report to {METRICS_SAVE_PATH}")
    return full_report


if __name__ == "__main__":
    train_and_evaluate_baseline()
