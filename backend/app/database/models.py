"""SQLAlchemy ORM models for persisting analyzed transactions and training runs."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from app.database.session import Base


class TransactionRecord(Base):
    __tablename__ = "transactions"

    id = Column(String(36), primary_key=True, index=True)
    time_seconds = Column(Float, nullable=False)
    amount = Column(Float, nullable=False, index=True)
    features_json = Column(Text, nullable=False)

    model_id = Column(String(64), nullable=False, index=True)
    fraud_probability = Column(Float, nullable=False, index=True)
    threshold = Column(Float, nullable=False)
    decision = Column(String(16), nullable=False, index=True)

    shap_base_value = Column(Float, nullable=False)
    shap_explanation_json = Column(Text, nullable=False)

    source = Column(String(16), nullable=False, default="single")
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )


class TrainingRunRecord(Base):
    __tablename__ = "training_runs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    trained_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    dataset_path = Column(String(512), nullable=False)
    split_strategy = Column(String(128), nullable=False)
    train_size = Column(Integer, nullable=False)
    test_size = Column(Integer, nullable=False)
    recommended_model = Column(String(64), nullable=False)
    metrics_json = Column(Text, nullable=False)
