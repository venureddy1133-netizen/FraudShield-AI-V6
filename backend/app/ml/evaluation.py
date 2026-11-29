"""Model evaluation metrics, curves, probability distributions, and documented model selection."""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

import numpy as np
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)


def _downsample_curve(x: np.ndarray, y: np.ndarray, max_points: int = 100) -> List[Dict[str, float]]:
    n = len(x)
    indices = np.arange(n) if n <= max_points else np.unique(np.linspace(0, n - 1, max_points, dtype=int))
    return [{"x": round(float(x[i]), 5), "y": round(float(y[i]), 5)} for i in indices]


def compute_threshold_metrics(y_true: np.ndarray, y_prob: np.ndarray, threshold: float = 0.5) -> Dict[str, Any]:
    y_true_arr = np.asarray(y_true, dtype=int)
    y_prob_arr = np.asarray(y_prob, dtype=float)
    y_pred = (y_prob_arr >= threshold).astype(int)

    tn, fp, fn, tp = confusion_matrix(y_true_arr, y_pred, labels=[0, 1]).ravel()
    precision = float(precision_score(y_true_arr, y_pred, zero_division=0))
    recall = float(recall_score(y_true_arr, y_pred, zero_division=0))
    f1 = float(f1_score(y_true_arr, y_pred, zero_division=0))
    fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
    fnr = float(fn / (fn + tp)) if (fn + tp) > 0 else 0.0

    return {
        "threshold": round(float(threshold), 4),
        "precision": round(precision, 5),
        "recall": round(recall, 5),
        "f1_score": round(f1, 5),
        "false_positive_rate": round(fpr, 6),
        "false_negative_rate": round(fnr, 6),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }


def find_optimal_f1_threshold(y_true: np.ndarray, y_prob: np.ndarray) -> float:
    precisions, recalls, thresholds = precision_recall_curve(y_true, y_prob)
    if len(thresholds) == 0:
        return 0.5
    f1_scores = (2.0 * precisions[:-1] * recalls[:-1]) / np.maximum(precisions[:-1] + recalls[:-1], 1e-12)
    best_idx = int(np.argmax(f1_scores))
    return round(float(np.clip(thresholds[best_idx], 0.05, 0.95)), 4)


def compute_probability_histogram(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> List[Dict[str, Any]]:
    y_true_arr = np.asarray(y_true, dtype=int)
    y_prob_arr = np.asarray(y_prob, dtype=float)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    bins: List[Dict[str, Any]] = []
    for i in range(n_bins):
        low, high = float(edges[i]), float(edges[i + 1])
        mask = (y_prob_arr >= low) & (y_prob_arr <= high if i == n_bins - 1 else y_prob_arr < high)
        legit_c = int(np.sum(mask & (y_true_arr == 0)))
        fraud_c = int(np.sum(mask & (y_true_arr == 1)))
        bins.append(
            {
                "range": f"{int(low * 100)}–{int(high * 100)}%",
                "low": round(low, 2),
                "high": round(high, 2),
                "legitimate_count": legit_c,
                "fraud_count": fraud_c,
                "total_count": legit_c + fraud_c,
            }
        )
    return bins


def evaluate_model_predictions(
    model_id: str,
    display_name: str,
    y_true: np.ndarray,
    y_prob: np.ndarray,
    default_threshold: float = 0.5,
    cv_summary: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    y_true_arr = np.asarray(y_true, dtype=int)
    y_prob_arr = np.asarray(y_prob, dtype=float)
    if np.any(y_prob_arr < 0.0) or np.any(y_prob_arr > 1.0):
        raise ValueError(f"Model '{model_id}' produced probabilities outside [0, 1].")

    roc_auc = float(roc_auc_score(y_true_arr, y_prob_arr))
    pr_auc = float(average_precision_score(y_true_arr, y_prob_arr))
    default_eval = compute_threshold_metrics(y_true_arr, y_prob_arr, threshold=default_threshold)
    optimal_threshold = find_optimal_f1_threshold(y_true_arr, y_prob_arr)
    optimal_eval = compute_threshold_metrics(y_true_arr, y_prob_arr, threshold=optimal_threshold)

    fpr_arr, tpr_arr, _ = roc_curve(y_true_arr, y_prob_arr)
    prec_arr, rec_arr, _ = precision_recall_curve(y_true_arr, y_prob_arr)

    return {
        "model_id": model_id,
        "display_name": display_name,
        "roc_auc": round(roc_auc, 5),
        "pr_auc": round(pr_auc, 5),
        "precision": optimal_eval["precision"],
        "recall": optimal_eval["recall"],
        "f1_score": optimal_eval["f1_score"],
        "false_positive_rate": optimal_eval["false_positive_rate"],
        "false_negative_rate": optimal_eval["false_negative_rate"],
        "confusion_matrix": optimal_eval["confusion_matrix"],
        "recommended_threshold": optimal_threshold,
        "default_threshold_metrics": default_eval,
        "optimal_threshold_metrics": optimal_eval,
        "roc_curve": [{"fpr": p["x"], "tpr": p["y"]} for p in _downsample_curve(fpr_arr, tpr_arr)],
        "pr_curve": [{"recall": p["x"], "precision": p["y"]} for p in _downsample_curve(rec_arr[::-1], prec_arr[::-1])],
        "probability_distribution": compute_probability_histogram(y_true_arr, y_prob_arr),
        "cv_summary": cv_summary or {},
        "test_set_size": int(len(y_true_arr)),
        "test_fraud_count": int(np.sum(y_true_arr == 1)),
    }


def select_recommended_model(model_metrics: Dict[str, Dict[str, Any]]) -> Tuple[str, str]:
    if not model_metrics:
        raise ValueError("Cannot select a recommended model from an empty metrics dictionary.")
    ranked = sorted(
        model_metrics.values(),
        key=lambda m: (m["pr_auc"], m["f1_score"], m["recall"]),
        reverse=True,
    )
    winner = ranked[0]
    rationale = (
        f"{winner['display_name']} is selected as the recommended model based on highest "
        f"chronological holdout PR-AUC ({winner['pr_auc']:.4f}), with F1-score "
        f"{winner['f1_score']:.4f}, Precision {winner['precision']:.4f}, Recall "
        f"{winner['recall']:.4f}, and False Positive Rate {winner['false_positive_rate']:.5f} "
        f"at threshold {winner['recommended_threshold']:.2f}. PR-AUC is prioritized over "
        "accuracy and ROC-AUC because legitimate transactions outnumber fraud by >500:1."
    )
    return winner["model_id"], rationale
