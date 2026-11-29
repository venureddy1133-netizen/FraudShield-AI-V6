"""REST API endpoints for FraudShield AI V6."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import ATTRIBUTION_DISCLAIMER, DEFAULT_DATASET_PATH, SUPPORTED_MODELS
from app.database.models import TrainingRunRecord, TransactionRecord
from app.database.session import get_db
from app.ml.data_loader import DatasetNotFoundError, DatasetValidationError
from app.ml.train import run_training_pipeline
from app.schemas.schemas import (
    BatchPredictResponse,
    ExplanationResponse,
    HealthResponse,
    PredictRequest,
    PredictResponse,
    RetrainRequest,
    RetrainResponse,
    TransactionDetailResponse,
    TransactionListResponse,
    TransactionSummaryItem,
)
from app.services.model_registry import ModelsNotTrainedError, registry
from app.services.scoring_service import score_batch_csv, score_single_transaction

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["System"])
def get_health(db: Session = Depends(get_db)) -> HealthResponse:
    db_ok = True
    tx_count = 0
    try:
        tx_count = int(db.query(func.count(TransactionRecord.id)).scalar() or 0)
    except Exception:
        db_ok = False

    dataset_present = DEFAULT_DATASET_PATH.exists() and DEFAULT_DATASET_PATH.is_file()
    models_loaded = registry.is_loaded

    if db_ok and models_loaded:
        status = "ok"
        message = "FraudShield AI V6 API is healthy and trained models are loaded."
    elif db_ok and not models_loaded:
        status = "degraded"
        message = (
            "API and SQLite database are running, but trained models are not loaded yet. "
            "Place creditcard.csv in backend/data/ and run `python -m app.ml.train` or POST /admin/retrain."
        )
    else:
        status = "degraded"
        message = "Database connectivity check failed."

    return HealthResponse(
        status=status,
        database_connected=db_ok,
        dataset_present=dataset_present,
        dataset_path=str(DEFAULT_DATASET_PATH),
        models_loaded=models_loaded,
        loaded_models=registry.loaded_model_ids(),
        recommended_model=registry.recommended_model_id,
        persisted_transactions_count=tx_count,
        message=message,
    )


@router.get("/models", tags=["Models"])
def list_models() -> Dict[str, Any]:
    if not registry.is_loaded or not registry.metadata:
        raise HTTPException(
            status_code=503,
            detail="Models are not trained yet. Download creditcard.csv into backend/data/ and run `python -m app.ml.train`.",
        )
    return {
        "trained_at": registry.metadata["trained_at"],
        "split_strategy": registry.metadata["split_strategy"],
        "recommended_model": registry.metadata["recommended_model"],
        "selection_rationale": registry.metadata["selection_rationale"],
        "default_threshold": registry.metadata["default_threshold"],
        "models": list(registry.metadata["models"].values()),
    }


@router.get("/metrics", tags=["Models"])
def get_metrics() -> Dict[str, Any]:
    if not registry.is_loaded or not registry.metrics:
        raise HTTPException(status_code=503, detail="Evaluation metrics are unavailable until models have been trained.")
    return {
        **registry.metrics,
        "shap_global": registry.shap_global or {},
        "attribution_disclaimer": ATTRIBUTION_DISCLAIMER,
    }


@router.get("/analytics/overview", tags=["Analytics"])
def get_analytics_overview(db: Session = Depends(get_db)) -> Dict[str, Any]:
    if not registry.is_loaded or not registry.eda_overview or not registry.metrics:
        raise HTTPException(status_code=503, detail="Analytics overview requires a completed training run on creditcard.csv.")

    rec_id = registry.recommended_model_id
    rec_metrics = registry.metrics["models"].get(rec_id, {})

    live_total = int(db.query(func.count(TransactionRecord.id)).scalar() or 0)
    live_review = int(
        db.query(func.count(TransactionRecord.id)).filter(TransactionRecord.decision == "REVIEW").scalar() or 0
    )
    live_avg_amount = float(db.query(func.avg(TransactionRecord.amount)).scalar() or 0.0)

    return {
        "trained_at": registry.metadata["trained_at"],
        "recommended_model": rec_id,
        "recommended_model_summary": {
            "model_id": rec_id,
            "display_name": rec_metrics.get("display_name"),
            "pr_auc": rec_metrics.get("pr_auc"),
            "roc_auc": rec_metrics.get("roc_auc"),
            "precision": rec_metrics.get("precision"),
            "recall": rec_metrics.get("recall"),
            "f1_score": rec_metrics.get("f1_score"),
            "false_positive_rate": rec_metrics.get("false_positive_rate"),
            "false_negative_rate": rec_metrics.get("false_negative_rate"),
            "recommended_threshold": rec_metrics.get("recommended_threshold"),
        },
        "evaluation_summary": {
            "train_size": registry.metadata["train_size"],
            "test_size": registry.metadata["test_size"],
            "train_fraud_count": registry.metadata["train_fraud_count"],
            "test_fraud_count": registry.metadata["test_fraud_count"],
            "split_strategy": registry.metadata["split_strategy"],
        },
        "live_scoring_summary": {
            "total_scored_transactions": live_total,
            "flagged_review_count": live_review,
            "low_risk_count": live_total - live_review,
            "average_scored_amount": round(live_avg_amount, 2),
        },
        "eda": registry.eda_overview,
        "probability_distribution": rec_metrics.get("probability_distribution", []),
        "holdout_samples": registry.holdout_samples or {"legitimate": [], "fraudulent": []},
    }


@router.get("/transactions", response_model=TransactionListResponse, tags=["Transactions"])
def list_transactions(
    decision: Optional[str] = Query(default=None, pattern="^(REVIEW|LOW_RISK)$"),
    model_id: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    min_amount: Optional[float] = Query(default=None, ge=0.0),
    max_amount: Optional[float] = Query(default=None, ge=0.0),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> TransactionListResponse:
    query = db.query(TransactionRecord)
    if decision:
        query = query.filter(TransactionRecord.decision == decision)
    if model_id:
        query = query.filter(TransactionRecord.model_id == model_id)
    if search:
        query = query.filter(TransactionRecord.id.contains(search.strip()))
    if min_amount is not None:
        query = query.filter(TransactionRecord.amount >= min_amount)
    if max_amount is not None:
        query = query.filter(TransactionRecord.amount <= max_amount)

    total = int(query.count())
    rows = query.order_by(TransactionRecord.created_at.desc()).offset(offset).limit(limit).all()
    items = [
        TransactionSummaryItem(
            id=r.id,
            time_seconds=r.time_seconds,
            amount=round(r.amount, 2),
            fraud_probability=round(r.fraud_probability, 6),
            threshold=round(r.threshold, 4),
            decision=r.decision,
            model_id=r.model_id,
            source=r.source,
            created_at=r.created_at,
        )
        for r in rows
    ]
    return TransactionListResponse(total=total, limit=limit, offset=offset, items=items)


@router.get("/transactions/{transaction_id}", response_model=TransactionDetailResponse, tags=["Transactions"])
def get_transaction(transaction_id: str, db: Session = Depends(get_db)) -> TransactionDetailResponse:
    record = db.query(TransactionRecord).filter(TransactionRecord.id == transaction_id).first()
    if record is None:
        raise HTTPException(status_code=404, detail=f"Transaction '{transaction_id}' not found.")

    explanation = json.loads(record.shap_explanation_json)
    return TransactionDetailResponse(
        id=record.id,
        time_seconds=record.time_seconds,
        amount=round(record.amount, 2),
        fraud_probability=round(record.fraud_probability, 6),
        threshold=round(record.threshold, 4),
        decision=record.decision,
        model_id=record.model_id,
        source=record.source,
        created_at=record.created_at,
        features=json.loads(record.features_json),
        shap_base_value=record.shap_base_value,
        top_shap_contributions=explanation["top_contributions"],
        positive_contributions=explanation["positive_contributions"],
        negative_contributions=explanation["negative_contributions"],
        attribution_disclaimer=explanation.get("attribution_disclaimer", ATTRIBUTION_DISCLAIMER),
    )


@router.post("/predict", response_model=PredictResponse, tags=["Prediction"])
def predict_single(request: PredictRequest, db: Session = Depends(get_db)) -> PredictResponse:
    try:
        result = score_single_transaction(
            features=request.features.to_feature_dict(),
            db=db,
            model_registry=registry,
            model_id=request.model_id,
            threshold=request.threshold,
            source="single",
        )
        return PredictResponse(**result)
    except ModelsNotTrainedError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/predict/batch", response_model=BatchPredictResponse, tags=["Prediction"])
async def predict_batch(
    file: UploadFile = File(...),
    model_id: Optional[str] = Query(default=None),
    threshold: Optional[float] = Query(default=None, ge=0.01, le=0.99),
    db: Session = Depends(get_db),
) -> BatchPredictResponse:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a valid .csv file.")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded CSV file is empty.")
    try:
        result = score_batch_csv(
            csv_bytes=content,
            db=db,
            model_registry=registry,
            model_id=model_id,
            threshold=threshold,
        )
        return BatchPredictResponse(**result)
    except ModelsNotTrainedError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/explanations/{transaction_id}", response_model=ExplanationResponse, tags=["Explainability"])
def get_explanation(transaction_id: str, db: Session = Depends(get_db)) -> ExplanationResponse:
    record = db.query(TransactionRecord).filter(TransactionRecord.id == transaction_id).first()
    if record is None:
        raise HTTPException(status_code=404, detail=f"Explanation for transaction '{transaction_id}' not found.")

    explanation = json.loads(record.shap_explanation_json)
    return ExplanationResponse(
        transaction_id=record.id,
        model_id=record.model_id,
        decision=record.decision,
        fraud_probability=round(record.fraud_probability, 6),
        threshold=round(record.threshold, 4),
        base_value=explanation["base_value"],
        top_contributions=explanation["top_contributions"],
        positive_contributions=explanation["positive_contributions"],
        negative_contributions=explanation["negative_contributions"],
        all_contributions=explanation["all_contributions"],
        attribution_disclaimer=explanation.get("attribution_disclaimer", ATTRIBUTION_DISCLAIMER),
    )


@router.get("/insights/shap-plot/{model_id}", tags=["Explainability"])
def get_shap_summary_plot(model_id: str):
    if model_id not in SUPPORTED_MODELS:
        raise HTTPException(status_code=404, detail=f"Unknown model_id '{model_id}'.")
    plot_path = registry.get_shap_plot_path(model_id)
    if not plot_path.exists():
        raise HTTPException(status_code=404, detail=f"SHAP summary plot for '{model_id}' not found.")
    return FileResponse(plot_path, media_type="image/png")


@router.post("/admin/retrain", response_model=RetrainResponse, tags=["Admin"])
def retrain_models(request: RetrainRequest = RetrainRequest(), db: Session = Depends(get_db)) -> RetrainResponse:
    try:
        result = run_training_pipeline(
            dataset_path=DEFAULT_DATASET_PATH,
            models_dir=registry.models_dir,
            reports_dir=registry.reports_dir,
            cv_folds=request.cv_folds,
            fast_mode=request.fast_mode,
        )
    except DatasetNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except DatasetValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Training pipeline failed: {exc}") from exc

    registry.load_artifacts()

    meta = result["metadata"]
    metrics_models = result["metrics"]["models"]
    run_record = TrainingRunRecord(
        trained_at=datetime.now(timezone.utc),
        dataset_path=meta["dataset_path"],
        split_strategy=meta["split_strategy"],
        train_size=meta["train_size"],
        test_size=meta["test_size"],
        recommended_model=meta["recommended_model"],
        metrics_json=json.dumps({
            mid: {
                "pr_auc": m["pr_auc"],
                "roc_auc": m["roc_auc"],
                "f1_score": m["f1_score"],
                "precision": m["precision"],
                "recall": m["recall"],
            }
            for mid, m in metrics_models.items()
        }),
    )
    db.add(run_record)
    db.commit()

    return RetrainResponse(
        status="completed",
        trained_at=meta["trained_at"],
        split_strategy=meta["split_strategy"],
        recommended_model=meta["recommended_model"],
        selection_rationale=meta["selection_rationale"],
        models_trained=list(metrics_models.keys()),
        metrics_summary={
            mid: {
                "pr_auc": m["pr_auc"],
                "roc_auc": m["roc_auc"],
                "precision": m["precision"],
                "recall": m["recall"],
                "f1_score": m["f1_score"],
                "recommended_threshold": m["recommended_threshold"],
            }
            for mid, m in metrics_models.items()
        },
    )
