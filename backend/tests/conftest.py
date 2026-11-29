"""Pytest fixtures using isolated synthetic test-only data (never mixed with real Kaggle evaluation)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import FEATURE_COLUMNS, TARGET_COLUMN
from app.database.session import Base
from app.ml.train import run_training_pipeline


def make_test_fixture_dataframe(n_rows: int = 360, fraud_count: int = 36, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    times = np.sort(rng.uniform(0.0, 172000.0, size=n_rows))
    classes = np.zeros(n_rows, dtype=int)
    classes[np.linspace(10, n_rows - 5, fraud_count, dtype=int)] = 1

    data: Dict[str, np.ndarray] = {"Time": times}
    for i in range(1, 29):
        col = f"V{i}"
        vals = rng.normal(0.0, 1.0, size=n_rows)
        if col == "V14":
            vals = np.where(classes == 1, rng.normal(-4.5, 0.8, size=n_rows), vals)
        elif col == "V17":
            vals = np.where(classes == 1, rng.normal(-3.8, 0.9, size=n_rows), vals)
        elif col == "V12":
            vals = np.where(classes == 1, rng.normal(-3.0, 0.7, size=n_rows), vals)
        elif col == "V4":
            vals = np.where(classes == 1, rng.normal(3.2, 0.8, size=n_rows), vals)
        data[col] = vals

    amounts = np.where(
        classes == 1,
        rng.uniform(250.0, 1800.0, size=n_rows),
        rng.exponential(scale=65.0, size=n_rows),
    )
    data["Amount"] = np.round(np.clip(amounts, 0.5, 5000.0), 2)
    data[TARGET_COLUMN] = classes
    return pd.DataFrame(data, columns=[*FEATURE_COLUMNS, TARGET_COLUMN])


@pytest.fixture(scope="session")
def test_csv_path(tmp_path_factory) -> Path:
    csv_path = tmp_path_factory.mktemp("fraudshield_data") / "creditcard_test_fixture.csv"
    make_test_fixture_dataframe().to_csv(csv_path, index=False)
    return csv_path


@pytest.fixture(scope="session")
def trained_artifacts(tmp_path_factory, test_csv_path: Path):
    base_dir = tmp_path_factory.mktemp("fraudshield_artifacts")
    models_dir = base_dir / "models"
    reports_dir = base_dir / "reports"
    result = run_training_pipeline(
        dataset_path=test_csv_path,
        models_dir=models_dir,
        reports_dir=reports_dir,
        cv_folds=3,
        fast_mode=True,
        shap_sample_size=60,
    )
    return {"models_dir": models_dir, "reports_dir": reports_dir, "result": result, "csv_path": test_csv_path}


@pytest.fixture()
def temp_db_session(tmp_path: Path):
    db_path = tmp_path / "test_fraudshield.db"
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False}, future=True)
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
    session = TestingSession()
    try:
        yield session, TestingSession
    finally:
        session.close()
        engine.dispose()
