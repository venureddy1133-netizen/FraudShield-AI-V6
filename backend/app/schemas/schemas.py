"""Pydantic v2 request and response schemas for FraudShield AI V6 API."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class TransactionFeatures(BaseModel):
    model_config = ConfigDict(extra="forbid")

    Time: float = Field(..., ge=0.0, description="Seconds elapsed since first transaction")
    V1: float
    V2: float
    V3: float
    V4: float
    V5: float
    V6: float
    V7: float
    V8: float
    V9: float
    V10: float
    V11: float
    V12: float
    V13: float
    V14: float
    V15: float
    V16: float
    V17: float
    V18: float
    V19: float
    V20: float
    V21: float
    V22: float
    V23: float
    V24: float
    V25: float
    V26: float
    V27: float
    V28: float
    Amount: float = Field(..., ge=0.0, description="Transaction monetary amount")

    def to_feature_dict(self) -> Dict[str, float]:
        return self.model_dump()


class PredictRequest(BaseModel):
    features: TransactionFeatures
    model_id: Optional[Literal["logistic_regression", "random_forest", "xgboost"]] = None
    threshold: Optional[float] = Field(default=None, ge=0.01, le=0.99)


class ShapContribution(BaseModel):
    feature: str
    feature_value: float
    shap_value: float
    abs_shap_value: float
    direction: Literal["increases_fraud_risk", "decreases_fraud_risk"]


class PredictResponse(BaseModel):
    transaction_id: str
    fraud_probability: float = Field(..., ge=0.0, le=1.0)
    threshold: float
    decision: Literal["REVIEW", "LOW_RISK"]
    model_id: str
    model_display_name: str
    amount: float
    time_seconds: float
    base_value: float
    top_shap_contributions: List[ShapContribution]
    positive_contributions: List[ShapContribution]
    negative_contributions: List[ShapContribution]
    attribution_disclaimer: str
    created_at: datetime


class BatchPredictItem(BaseModel):
    row_index: int
    transaction_id: str
    amount: float
    fraud_probability: float = Field(..., ge=0.0, le=1.0)
    threshold: float
    decision: Literal["REVIEW", "LOW_RISK"]
    model_id: str
    top_shap_contributions: List[ShapContribution]


class BatchPredictResponse(BaseModel):
    model_id: str
    threshold: float
    total_rows_received: int
    valid_rows_scored: int
    invalid_rows_skipped: int
    invalid_row_indices: List[int]
    review_count: int
    low_risk_count: int
    average_fraud_probability: float
    results: List[BatchPredictItem]
    attribution_disclaimer: str


class TransactionSummaryItem(BaseModel):
    id: str
    time_seconds: float
    amount: float
    fraud_probability: float
    threshold: float
    decision: Literal["REVIEW", "LOW_RISK"]
    model_id: str
    source: str
    created_at: datetime


class TransactionListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: List[TransactionSummaryItem]


class TransactionDetailResponse(TransactionSummaryItem):
    features: Dict[str, float]
    shap_base_value: float
    top_shap_contributions: List[ShapContribution]
    positive_contributions: List[ShapContribution]
    negative_contributions: List[ShapContribution]
    attribution_disclaimer: str


class ExplanationResponse(BaseModel):
    transaction_id: str
    model_id: str
    decision: Literal["REVIEW", "LOW_RISK"]
    fraud_probability: float
    threshold: float
    base_value: float
    top_contributions: List[ShapContribution]
    positive_contributions: List[ShapContribution]
    negative_contributions: List[ShapContribution]
    all_contributions: List[ShapContribution]
    attribution_disclaimer: str


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    database_connected: bool
    dataset_present: bool
    dataset_path: str
    models_loaded: bool
    loaded_models: List[str]
    recommended_model: Optional[str]
    persisted_transactions_count: int
    message: str


class RetrainRequest(BaseModel):
    cv_folds: int = Field(default=5, ge=2, le=10)
    fast_mode: bool = False


class RetrainResponse(BaseModel):
    status: Literal["completed"]
    trained_at: str
    split_strategy: str
    recommended_model: str
    selection_rationale: str
    models_trained: List[str]
    metrics_summary: Dict[str, Dict[str, Any]]
