"""Exploratory Data Analysis (EDA) module producing genuine dataset statistics for API & reports."""

from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
import pandas as pd

from app.config import FEATURE_COLUMNS, TARGET_COLUMN
from app.ml.data_loader import DataQualityReport


def compute_eda_summary(df: pd.DataFrame, quality_report: DataQualityReport) -> Dict[str, Any]:
    legit_df = df[df[TARGET_COLUMN] == 0]
    fraud_df = df[df[TARGET_COLUMN] == 1]

    total = len(df)
    class_distribution = [
        {
            "label": "Legitimate",
            "class_value": 0,
            "count": int(len(legit_df)),
            "percentage": round(float(len(legit_df) / total * 100.0), 4),
        },
        {
            "label": "Fraudulent",
            "class_value": 1,
            "count": int(len(fraud_df)),
            "percentage": round(float(len(fraud_df) / total * 100.0), 4),
        },
    ]

    def _amount_stats(series: pd.Series) -> Dict[str, float]:
        return {
            "mean": round(float(series.mean()), 2),
            "median": round(float(series.median()), 2),
            "std": round(float(series.std(ddof=0)), 2),
            "min": round(float(series.min()), 2),
            "p90": round(float(series.quantile(0.90)), 2),
            "p99": round(float(series.quantile(0.99)), 2),
            "max": round(float(series.max()), 2),
        }

    amount_bins = [0.0, 10.0, 50.0, 100.0, 250.0, 500.0, 1000.0, 2500.0, float("inf")]
    amount_labels = ["$0–10", "$10–50", "$50–100", "$100–250", "$250–500", "$500–1k", "$1k–2.5k", "$2.5k+"]
    legit_counts = pd.cut(legit_df["Amount"], bins=amount_bins, labels=amount_labels, include_lowest=True).value_counts().reindex(amount_labels, fill_value=0)
    fraud_counts = pd.cut(fraud_df["Amount"], bins=amount_bins, labels=amount_labels, include_lowest=True).value_counts().reindex(amount_labels, fill_value=0)

    amount_distribution: List[Dict[str, Any]] = []
    for label in amount_labels:
        l_cnt = int(legit_counts[label])
        f_cnt = int(fraud_counts[label])
        amount_distribution.append(
            {
                "bucket": label,
                "legitimate_count": l_cnt,
                "fraud_count": f_cnt,
                "legitimate_pct": round(l_cnt / max(len(legit_df), 1) * 100.0, 3),
                "fraud_pct": round(f_cnt / max(len(fraud_df), 1) * 100.0, 3),
            }
        )

    min_t = float(df["Time"].min())
    max_t = float(df["Time"].max())
    span_hours = max((max_t - min_t) / 3600.0, 1.0)
    n_buckets = min(24, max(6, int(round(span_hours / 2.0))))
    edges = np.linspace(min_t, max_t + 1e-6, n_buckets + 1)
    time_bins = pd.cut(df["Time"], bins=edges, include_lowest=True)

    time_trends: List[Dict[str, Any]] = []
    for idx, interval in enumerate(time_bins.cat.categories):
        sub = df[time_bins == interval]
        sub_total = int(len(sub))
        sub_fraud = int((sub[TARGET_COLUMN] == 1).sum())
        sub_legit = sub_total - sub_fraud
        start_hr = round(float(interval.left) / 3600.0, 1)
        end_hr = round(float(interval.right) / 3600.0, 1)
        time_trends.append(
            {
                "bucket_index": idx,
                "label": f"{start_hr:.0f}h–{end_hr:.0f}h",
                "start_seconds": round(float(interval.left), 1),
                "end_seconds": round(float(interval.right), 1),
                "total_transactions": sub_total,
                "legitimate_count": sub_legit,
                "fraud_count": sub_fraud,
                "fraud_rate_pct": round((sub_fraud / sub_total * 100.0) if sub_total > 0 else 0.0, 4),
            }
        )

    corr_series = df[FEATURE_COLUMNS].corrwith(df[TARGET_COLUMN]).fillna(0.0)
    correlations = [
        {"feature": feat, "correlation": round(float(val), 5), "abs_correlation": round(abs(float(val)), 5)}
        for feat, val in corr_series.items()
    ]
    correlations.sort(key=lambda item: item["abs_correlation"], reverse=True)

    return {
        "data_quality": quality_report.to_dict(),
        "dataset_summary": {
            "total_transactions": int(total),
            "legitimate_transactions": int(len(legit_df)),
            "fraudulent_transactions": int(len(fraud_df)),
            "fraud_rate_pct": round(float(len(fraud_df) / total * 100.0), 4),
            "average_amount": round(float(df["Amount"].mean()), 2),
            "median_amount": round(float(df["Amount"].median()), 2),
            "time_span_hours": round(span_hours, 2),
        },
        "class_distribution": class_distribution,
        "amount_stats": {
            "overall": _amount_stats(df["Amount"]),
            "legitimate": _amount_stats(legit_df["Amount"]),
            "fraudulent": _amount_stats(fraud_df["Amount"]),
        },
        "amount_distribution": amount_distribution,
        "time_trends": time_trends,
        "top_correlations_with_class": correlations[:15],
    }
