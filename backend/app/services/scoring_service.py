"""Real-time single and CSV batch fraud scoring engine with SHAP explainability and SQLite persistence."""

from __future__ import annotations

import io
import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sqlalchemy.orm import Session

from app.config import ATTRIBUTION_DISCLAIMER, FEATURE_COLUMNS, MODEL_DISPLAY_NAMES
from app.database.models import TransactionRecord
from app.ml.explainability import compute_shap_values, format_single_transaction_explanation
from app.ml.preprocessing import transform_features_to_dataframe
from app.services.model_registry import ModelRegistry


def score_single_transaction(
    features: Dict[str, float],
    db: Session,
    model_registry: ModelRegistry,
    model_id: Optional[str] = None,
    threshold: Optional[float] = None,
    source: str = "single",
) -> Dict[str, Any]:
    resolved_model_id, estimator, explainer, preprocessor = model_registry.get_model_and_explainer(model_id)
    effective_threshold = (
        float(threshold)
        if threshold is not None
        else model_registry.get_default_threshold(resolved_model_id)
    )

    ordered_features = {col: float(features[col]) for col in FEATURE_COLUMNS}
    raw_df = pd.DataFrame([ordered_features], columns=FEATURE_COLUMNS)
    scaled_df = transform_features_to_dataframe(preprocessor, raw_df)

    prob = float(np.clip(estimator.predict_proba(scaled_df)[0, 1], 0.0, 1.0))
    decision = "REVIEW" if prob >= effective_threshold else "LOW_RISK"

    shap_matrix, base_value = compute_shap_values(explainer, scaled_df)
    explanation = format_single_transaction_explanation(
        shap_row=shap_matrix[0],
        raw_feature_values=ordered_features,
        base_value=base_value,
        model_id=resolved_model_id,
        top_n=10,
    )

    tx_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc)

    record = TransactionRecord(
        id=tx_id,
        time_seconds=ordered_features["Time"],
        amount=ordered_features["Amount"],
        features_json=json.dumps(ordered_features),
        model_id=resolved_model_id,
        fraud_probability=prob,
        threshold=effective_threshold,
        decision=decision,
        shap_base_value=explanation["base_value"],
        shap_explanation_json=json.dumps(explanation),
        source=source,
        created_at=created_at,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "transaction_id": tx_id,
        "fraud_probability": round(prob, 6),
        "threshold": round(effective_threshold, 4),
        "decision": decision,
        "model_id": resolved_model_id,
        "model_display_name": MODEL_DISPLAY_NAMES.get(resolved_model_id, resolved_model_id),
        "amount": round(ordered_features["Amount"], 2),
        "time_seconds": round(ordered_features["Time"], 2),
        "base_value": explanation["base_value"],
        "top_shap_contributions": explanation["top_contributions"],
        "positive_contributions": explanation["positive_contributions"],
        "negative_contributions": explanation["negative_contributions"],
        "attribution_disclaimer": ATTRIBUTION_DISCLAIMER,
        "created_at": created_at,
    }


def score_batch_csv(
    csv_bytes: bytes,
    db: Session,
    model_registry: ModelRegistry,
    model_id: Optional[str] = None,
    threshold: Optional[float] = None,
    max_rows: int = 1000,
) -> Dict[str, Any]:
    resolved_model_id, estimator, explainer, preprocessor = model_registry.get_model_and_explainer(model_id)
    effective_threshold = (
        float(threshold)
        if threshold is not None
        else model_registry.get_default_threshold(resolved_model_id)
    )

    try:
        raw_df = pd.read_csv(io.BytesIO(csv_bytes))
    except Exception as exc:
        raise ValueError(f"Could not parse uploaded CSV file: {exc}") from exc

    if raw_df.empty:
        raise ValueError("Uploaded CSV file contains no rows.")

    missing_cols = [col for col in FEATURE_COLUMNS if col not in raw_df.columns]
    if missing_cols:
        raise ValueError(f"Uploaded CSV is missing required feature columns: {missing_cols}.")

    if len(raw_df) > max_rows:
        raise ValueError(f"Batch size {len(raw_df)} exceeds the interactive limit of {max_rows} rows per upload.")

    total_received = int(len(raw_df))
    work_df = raw_df[FEATURE_COLUMNS].copy()
    for col in FEATURE_COLUMNS:
        work_df[col] = pd.to_numeric(work_df[col], errors="coerce")
    work_df.replace([np.inf, -np.inf], np.nan, inplace=True)

    valid_mask = (
        work_df[FEATURE_COLUMNS].notna().all(axis=1)
        & (work_df["Amount"] >= 0.0)
        & (work_df["Time"] >= 0.0)
    )
    invalid_indices = [int(i) for i in work_df.index[~valid_mask].tolist()]
    valid_df = work_df.loc[valid_mask].copy()
    if valid_df.empty:
        raise ValueError("No valid transaction rows remained after numeric validation.")

    valid_row_indices = [int(i) for i in valid_df.index.tolist()]
    valid_df_reset = valid_df.reset_index(drop=True)
    scaled_df = transform_features_to_dataframe(preprocessor, valid_df_reset)

    probs = np.clip(estimator.predict_proba(scaled_df)[:, 1], 0.0, 1.0)
    shap_matrix, base_value = compute_shap_values(explainer, scaled_df)

    created_at = datetime.now(timezone.utc)
    records_to_insert: List[TransactionRecord] = []
    results: List[Dict[str, Any]] = []
    review_count = 0

    for i in range(len(valid_df_reset)):
        prob = float(probs[i])
        decision = "REVIEW" if prob >= effective_threshold else "LOW_RISK"
        if decision == "REVIEW":
            review_count += 1

        row_dict = {col: float(valid_df_reset.loc[i, col]) for col in FEATURE_COLUMNS}
        explanation = format_single_transaction_explanation(
            shap_row=shap_matrix[i],
            raw_feature_values=row_dict,
            base_value=base_value,
            model_id=resolved_model_id,
            top_n=8,
        )
        tx_id = str(uuid.uuid4())
        records_to_insert.append(
            TransactionRecord(
                id=tx_id,
                time_seconds=row_dict["Time"],
                amount=row_dict["Amount"],
                features_json=json.dumps(row_dict),
                model_id=resolved_model_id,
                fraud_probability=prob,
                threshold=effective_threshold,
                decision=decision,
                shap_base_value=explanation["base_value"],
                shap_explanation_json=json.dumps(explanation),
                source="batch",
                created_at=created_at,
            )
        )
        results.append(
            {
                "row_index": valid_row_indices[i],
                "transaction_id": tx_id,
                "amount": round(row_dict["Amount"], 2),
                "fraud_probability": round(prob, 6),
                "threshold": round(effective_threshold, 4),
                "decision": decision,
                "model_id": resolved_model_id,
                "top_shap_contributions": explanation["top_contributions"][:5],
            }
        )

    db.add_all(records_to_insert)
    db.commit()

    valid_count = len(results)
    return {
        "model_id": resolved_model_id,
        "threshold": round(effective_threshold, 4),
        "total_rows_received": total_received,
        "valid_rows_scored": valid_count,
        "invalid_rows_skipped": len(invalid_indices),
        "invalid_row_indices": invalid_indices,
        "review_count": review_count,
        "low_risk_count": valid_count - review_count,
        "average_fraud_probability": round(float(np.mean(probs)), 6),
        "results": results,
        "attribution_disclaimer": ATTRIBUTION_DISCLAIMER,
    }
