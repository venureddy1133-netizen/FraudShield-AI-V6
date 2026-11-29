"""Reproducible end-to-end training, evaluation, and SHAP artifact generation pipeline.

Run from the `backend/` directory:
    python -m app.ml.train
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier

from app.config import (
    CV_FOLDS,
    DEFAULT_DATASET_PATH,
    DEFAULT_DECISION_THRESHOLD,
    FEATURE_COLUMNS,
    MODEL_DISPLAY_NAMES,
    MODELS_DIR,
    RANDOM_STATE,
    REPORTS_DIR,
    TIME_HOLDOUT_FRACTION,
)
from app.ml.data_loader import load_and_validate_dataset
from app.ml.eda import compute_eda_summary
from app.ml.evaluation import evaluate_model_predictions, select_recommended_model
from app.ml.explainability import build_shap_explainer, compute_global_shap_importance
from app.ml.preprocessing import (
    build_preprocessor,
    get_stratified_cv,
    time_based_holdout_split,
    transform_features_to_dataframe,
)
from app.utils.logging_config import logger


def _build_estimators(scale_pos_weight: float, fast_mode: bool = False) -> Dict[str, Any]:
    return {
        "logistic_regression": LogisticRegression(
            class_weight="balanced",
            max_iter=1000,
            C=1.0,
            solver="lbfgs",
            random_state=RANDOM_STATE,
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=40 if fast_mode else 200,
            max_depth=10 if fast_mode else 14,
            min_samples_leaf=2,
            class_weight="balanced_subsample",
            n_jobs=-1,
            random_state=RANDOM_STATE,
        ),
        "xgboost": XGBClassifier(
            n_estimators=50 if fast_mode else 250,
            max_depth=5 if fast_mode else 6,
            learning_rate=0.08,
            subsample=0.85,
            colsample_bytree=0.85,
            scale_pos_weight=scale_pos_weight,
            eval_metric="aucpr",
            tree_method="hist",
            n_jobs=-1,
            random_state=RANDOM_STATE,
        ),
    }


def _run_stratified_cv(model_id: str, estimator_factory_fn, X_train: pd.DataFrame, y_train: pd.Series, n_splits: int = CV_FOLDS) -> Dict[str, Any]:
    min_class_count = int(y_train.value_counts().min())
    effective_splits = max(2, min(n_splits, min_class_count))
    skf = get_stratified_cv(n_splits=effective_splits, random_state=RANDOM_STATE)

    pr_aucs: List[float] = []
    roc_aucs: List[float] = []
    f1s: List[float] = []

    for tr_idx, val_idx in skf.split(X_train, y_train):
        X_tr, X_val = X_train.iloc[tr_idx], X_train.iloc[val_idx]
        y_tr, y_val = y_train.iloc[tr_idx], y_train.iloc[val_idx]
        fold_spw = float(int((y_tr == 0).sum()) / max(int((y_tr == 1).sum()), 1))

        pipe = Pipeline([("preprocessor", build_preprocessor()), ("classifier", estimator_factory_fn(fold_spw))])
        pipe.fit(X_tr, y_tr)
        val_prob = pipe.predict_proba(X_val)[:, 1]
        val_pred = (val_prob >= DEFAULT_DECISION_THRESHOLD).astype(int)

        pr_aucs.append(float(average_precision_score(y_val, val_prob)))
        roc_aucs.append(float(roc_auc_score(y_val, val_prob)))
        f1s.append(float(f1_score(y_val, val_pred, zero_division=0)))

    return {
        "n_splits": effective_splits,
        "mean_pr_auc": round(float(np.mean(pr_aucs)), 5),
        "std_pr_auc": round(float(np.std(pr_aucs)), 5),
        "mean_roc_auc": round(float(np.mean(roc_aucs)), 5),
        "std_roc_auc": round(float(np.std(roc_aucs)), 5),
        "mean_f1_at_0_5": round(float(np.mean(f1s)), 5),
    }


def _extract_real_holdout_samples(X_test: pd.DataFrame, y_test: pd.Series, n_per_class: int = 5) -> Dict[str, List[Dict[str, Any]]]:
    def _serialize(indices: List[int], label: str) -> List[Dict[str, Any]]:
        samples = []
        for rank, idx in enumerate(indices, start=1):
            row = X_test.loc[idx, FEATURE_COLUMNS]
            samples.append(
                {
                    "sample_label": f"Holdout {label} #{rank} (Amount: ${row['Amount']:.2f})",
                    "ground_truth_class": int(y_test.loc[idx]),
                    "features": {col: round(float(row[col]), 6) for col in FEATURE_COLUMNS},
                }
            )
        return samples

    return {
        "legitimate": _serialize(y_test[y_test == 0].index.tolist()[:n_per_class], "Legitimate"),
        "fraudulent": _serialize(y_test[y_test == 1].index.tolist()[:n_per_class], "Fraud"),
    }


def run_training_pipeline(
    dataset_path: Path | str = DEFAULT_DATASET_PATH,
    models_dir: Path | str = MODELS_DIR,
    reports_dir: Path | str = REPORTS_DIR,
    test_fraction: float = TIME_HOLDOUT_FRACTION,
    cv_folds: int = CV_FOLDS,
    fast_mode: bool = False,
    shap_sample_size: int = 400,
) -> Dict[str, Any]:
    models_out = Path(models_dir)
    reports_out = Path(reports_dir)
    models_out.mkdir(parents=True, exist_ok=True)
    reports_out.mkdir(parents=True, exist_ok=True)

    df, quality_report = load_and_validate_dataset(dataset_path)
    eda_summary = compute_eda_summary(df, quality_report)
    split = time_based_holdout_split(df, test_fraction=test_fraction)

    preprocessor = build_preprocessor()
    preprocessor.fit(split.X_train[FEATURE_COLUMNS])
    X_train_scaled = transform_features_to_dataframe(preprocessor, split.X_train)
    X_test_scaled = transform_features_to_dataframe(preprocessor, split.X_test)

    scale_pos_weight = float(int((split.y_train == 0).sum()) / max(int((split.y_train == 1).sum()), 1))
    background_scaled = X_train_scaled.sample(n=min(200, len(X_train_scaled)), random_state=RANDOM_STATE).reset_index(drop=True)

    test_fraud_idx = split.y_test[split.y_test == 1].index
    test_legit_idx = split.y_test[split.y_test == 0].index
    n_fraud_shap = min(len(test_fraud_idx), max(1, shap_sample_size // 4))
    n_legit_shap = min(len(test_legit_idx), max(1, shap_sample_size - n_fraud_shap))
    rng = np.random.default_rng(RANDOM_STATE)
    shap_eval_indices = np.concatenate([
        rng.choice(test_fraud_idx, size=n_fraud_shap, replace=False),
        rng.choice(test_legit_idx, size=n_legit_shap, replace=False),
    ])
    X_test_shap_sample = X_test_scaled.iloc[shap_eval_indices].reset_index(drop=True)

    estimators = _build_estimators(scale_pos_weight=scale_pos_weight, fast_mode=fast_mode)
    model_metrics: Dict[str, Dict[str, Any]] = {}
    shap_global_reports: Dict[str, Dict[str, Any]] = {}

    for model_id, estimator in estimators.items():
        logger.info("Running %d-fold Stratified CV for %s...", cv_folds, model_id)
        cv_summary = _run_stratified_cv(
            model_id=model_id,
            estimator_factory_fn=lambda spw, mid=model_id: _build_estimators(spw, fast_mode=fast_mode)[mid],
            X_train=split.X_train,
            y_train=split.y_train,
            n_splits=cv_folds,
        )
        logger.info("Training final %s on %d training rows...", model_id, len(X_train_scaled))
        estimator.fit(X_train_scaled, split.y_train)

        y_prob = estimator.predict_proba(X_test_scaled)[:, 1]
        metrics = evaluate_model_predictions(
            model_id=model_id,
            display_name=MODEL_DISPLAY_NAMES[model_id],
            y_true=split.y_test.to_numpy(),
            y_prob=y_prob,
            default_threshold=DEFAULT_DECISION_THRESHOLD,
            cv_summary=cv_summary,
        )
        model_metrics[model_id] = metrics
        joblib.dump(estimator, models_out / f"{model_id}.joblib")

        logger.info("Computing genuine SHAP global importance for %s...", model_id)
        explainer = build_shap_explainer(model_id, estimator, background_scaled)
        shap_global_reports[model_id] = compute_global_shap_importance(
            model_id=model_id,
            explainer=explainer,
            X_sample_scaled=X_test_shap_sample,
            summary_plot_path=reports_out / f"shap_summary_{model_id}.png",
        )

    recommended_model_id, selection_rationale = select_recommended_model(model_metrics)
    joblib.dump(preprocessor, models_out / "preprocessor.joblib")
    joblib.dump(background_scaled, models_out / "shap_background.joblib")

    trained_at = datetime.now(timezone.utc).isoformat()
    metadata = {
        "trained_at": trained_at,
        "dataset_path": str(Path(dataset_path).resolve()),
        "split_strategy": split.split_strategy,
        "train_size": int(len(split.X_train)),
        "test_size": int(len(split.X_test)),
        "train_fraud_count": int((split.y_train == 1).sum()),
        "test_fraud_count": int((split.y_test == 1).sum()),
        "train_time_range": list(split.train_time_range),
        "test_time_range": list(split.test_time_range),
        "feature_columns": FEATURE_COLUMNS,
        "recommended_model": recommended_model_id,
        "selection_rationale": selection_rationale,
        "default_threshold": model_metrics[recommended_model_id]["recommended_threshold"],
        "models": {
            mid: {
                "model_id": mid,
                "display_name": MODEL_DISPLAY_NAMES[mid],
                "is_recommended": mid == recommended_model_id,
                "recommended_threshold": model_metrics[mid]["recommended_threshold"],
                "pr_auc": model_metrics[mid]["pr_auc"],
                "roc_auc": model_metrics[mid]["roc_auc"],
                "f1_score": model_metrics[mid]["f1_score"],
                "precision": model_metrics[mid]["precision"],
                "recall": model_metrics[mid]["recall"],
                "artifact_file": f"{mid}.joblib",
            }
            for mid in estimators.keys()
        },
    }
    metrics_payload = {
        "trained_at": trained_at,
        "split_strategy": split.split_strategy,
        "recommended_model": recommended_model_id,
        "selection_rationale": selection_rationale,
        "models": model_metrics,
    }
    holdout_samples = _extract_real_holdout_samples(split.X_test, split.y_test, n_per_class=5)

    (models_out / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    (reports_out / "metrics.json").write_text(json.dumps(metrics_payload, indent=2), encoding="utf-8")
    (reports_out / "eda_overview.json").write_text(json.dumps(eda_summary, indent=2), encoding="utf-8")
    (reports_out / "shap_global.json").write_text(json.dumps(shap_global_reports, indent=2), encoding="utf-8")
    (reports_out / "sample_holdout_transactions.json").write_text(json.dumps(holdout_samples, indent=2), encoding="utf-8")

    return {"metadata": metadata, "metrics": metrics_payload, "eda": eda_summary, "shap_global": shap_global_reports}


def main() -> None:
    parser = argparse.ArgumentParser(description="Train FraudShield AI V6 models on creditcard.csv")
    parser.add_argument("--dataset", type=str, default=str(DEFAULT_DATASET_PATH))
    parser.add_argument("--models-dir", type=str, default=str(MODELS_DIR))
    parser.add_argument("--reports-dir", type=str, default=str(REPORTS_DIR))
    parser.add_argument("--cv-folds", type=int, default=CV_FOLDS)
    parser.add_argument("--fast", action="store_true")
    args = parser.parse_args()

    result = run_training_pipeline(
        dataset_path=args.dataset,
        models_dir=args.models_dir,
        reports_dir=args.reports_dir,
        cv_folds=args.cv_folds,
        fast_mode=args.fast,
    )
    meta = result["metadata"]
    print("\n=== FraudShield AI V6 Training Complete ===")
    print(f"Split Strategy   : {meta['split_strategy']}")
    print(f"Train / Test Rows: {meta['train_size']:,} / {meta['test_size']:,}")
    print(f"Recommended Model: {meta['recommended_model']}")
    for m in result["metrics"]["models"].values():
        print(
            f"  - {m['display_name']:<20} | PR-AUC={m['pr_auc']:.4f} | ROC-AUC={m['roc_auc']:.4f} "
            f"| F1={m['f1_score']:.4f} | P={m['precision']:.4f} | R={m['recall']:.4f}"
        )


if __name__ == "__main__":
    main()
