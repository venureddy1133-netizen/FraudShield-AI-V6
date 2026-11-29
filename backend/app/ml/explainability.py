"""Genuine SHAP explainability for Logistic Regression (LinearExplainer) and Tree models (TreeExplainer)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

from app.config import ATTRIBUTION_DISCLAIMER, FEATURE_COLUMNS
from app.utils.logging_config import logger


def _extract_positive_class_shap(raw_values: Any, n_features: int) -> np.ndarray:
    if hasattr(raw_values, "values"):
        raw_values = raw_values.values
    if isinstance(raw_values, list):
        arr = np.asarray(raw_values[1] if len(raw_values) > 1 else raw_values[0], dtype=np.float64)
    else:
        arr = np.asarray(raw_values, dtype=np.float64)
    if arr.ndim == 3:
        arr = arr[:, :, 1] if arr.shape[2] > 1 else arr[:, :, 0]
    elif arr.ndim == 1:
        arr = arr.reshape(1, -1)
    if arr.shape[1] != n_features:
        raise ValueError(f"Unexpected SHAP array shape {arr.shape}; expected (*, {n_features}).")
    return arr


def _extract_positive_base_value(expected_value: Any) -> float:
    if isinstance(expected_value, (list, tuple)):
        return float(expected_value[1] if len(expected_value) > 1 else expected_value[0])
    arr = np.asarray(expected_value)
    if arr.ndim == 0:
        return float(arr.item())
    if arr.size >= 2:
        return float(arr.ravel()[1])
    return float(arr.ravel()[0])


def build_shap_explainer(model_id: str, estimator: Any, background_scaled: pd.DataFrame) -> Any:
    if model_id == "logistic_regression":
        masker = shap.maskers.Independent(background_scaled[FEATURE_COLUMNS])
        return shap.LinearExplainer(estimator, masker)
    if model_id in ("random_forest", "xgboost"):
        return shap.TreeExplainer(estimator)
    raise ValueError(f"Unsupported model_id for SHAP explainer: '{model_id}'")


def compute_shap_values(explainer: Any, X_scaled: pd.DataFrame) -> Tuple[np.ndarray, float]:
    X_ordered = X_scaled[FEATURE_COLUMNS]
    raw_shap = explainer.shap_values(X_ordered)
    shap_matrix = _extract_positive_class_shap(raw_shap, n_features=len(FEATURE_COLUMNS))
    base_value = _extract_positive_base_value(explainer.expected_value)
    return shap_matrix, base_value


def compute_global_shap_importance(
    model_id: str,
    explainer: Any,
    X_sample_scaled: pd.DataFrame,
    summary_plot_path: Path | None = None,
) -> Dict[str, Any]:
    X_ordered = X_sample_scaled[FEATURE_COLUMNS]
    shap_matrix, base_value = compute_shap_values(explainer, X_ordered)
    mean_abs = np.mean(np.abs(shap_matrix), axis=0)
    mean_signed = np.mean(shap_matrix, axis=0)

    importances = [
        {
            "feature": feat,
            "mean_abs_shap": round(float(mean_abs[i]), 6),
            "mean_shap": round(float(mean_signed[i]), 6),
        }
        for i, feat in enumerate(FEATURE_COLUMNS)
    ]
    importances.sort(key=lambda item: item["mean_abs_shap"], reverse=True)

    plot_saved = False
    if summary_plot_path is not None:
        try:
            summary_plot_path.parent.mkdir(parents=True, exist_ok=True)
            plt.figure(figsize=(10, 6.5), dpi=140)
            shap.summary_plot(shap_matrix, X_ordered, feature_names=FEATURE_COLUMNS, max_display=15, show=False)
            plt.tight_layout()
            plt.savefig(summary_plot_path, bbox_inches="tight", facecolor="#ffffff")
            plt.close("all")
            plot_saved = True
        except Exception as exc:
            logger.warning("Could not save SHAP summary plot for %s: %s", model_id, exc)
            plt.close("all")

    return {
        "model_id": model_id,
        "sample_size": int(len(X_ordered)),
        "base_value": round(base_value, 6),
        "feature_importance": importances,
        "summary_plot_available": plot_saved,
        "attribution_disclaimer": ATTRIBUTION_DISCLAIMER,
    }


def format_single_transaction_explanation(
    shap_row: np.ndarray,
    raw_feature_values: Dict[str, float],
    base_value: float,
    model_id: str,
    top_n: int = 10,
) -> Dict[str, Any]:
    all_contributions: List[Dict[str, Any]] = []
    for idx, feat in enumerate(FEATURE_COLUMNS):
        s_val = float(shap_row[idx])
        all_contributions.append(
            {
                "feature": feat,
                "feature_value": round(float(raw_feature_values[feat]), 6),
                "shap_value": round(s_val, 6),
                "abs_shap_value": round(abs(s_val), 6),
                "direction": "increases_fraud_risk" if s_val >= 0 else "decreases_fraud_risk",
            }
        )
    all_contributions.sort(key=lambda item: item["abs_shap_value"], reverse=True)
    return {
        "model_id": model_id,
        "base_value": round(float(base_value), 6),
        "top_contributions": all_contributions[:top_n],
        "positive_contributions": [c for c in all_contributions if c["shap_value"] > 0][:top_n],
        "negative_contributions": [c for c in all_contributions if c["shap_value"] < 0][:top_n],
        "all_contributions": all_contributions,
        "attribution_disclaimer": ATTRIBUTION_DISCLAIMER,
    }
