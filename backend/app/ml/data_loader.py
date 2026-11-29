"""Dataset loading, validation, and data-quality reporting for creditcard.csv."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, Tuple

import numpy as np
import pandas as pd

from app.config import DEFAULT_DATASET_PATH, EXPECTED_COLUMNS, FEATURE_COLUMNS, TARGET_COLUMN
from app.utils.logging_config import logger


class DatasetNotFoundError(FileNotFoundError):
    """Raised when the expected creditcard.csv dataset is missing."""


class DatasetValidationError(ValueError):
    """Raised when the dataset violates required schema or value constraints."""


@dataclass
class DataQualityReport:
    dataset_path: str
    raw_row_count: int
    clean_row_count: int
    column_count: int
    missing_values_total: int
    missing_values_by_column: Dict[str, int]
    duplicate_row_count: int
    invalid_records_dropped: int
    legitimate_count: int
    fraudulent_count: int
    fraud_ratio: float
    imbalance_ratio_legit_to_fraud: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def check_dataset_exists(dataset_path: Path | str = DEFAULT_DATASET_PATH) -> Path:
    """Verify that the dataset file exists locally and provide actionable guidance if not."""
    path = Path(dataset_path)
    if not path.exists() or not path.is_file():
        raise DatasetNotFoundError(
            f"Credit card fraud dataset not found at '{path}'.\n"
            "Please download the public Kaggle dataset:\n"
            "  https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud\n"
            f"Extract 'creditcard.csv' and place it at:\n  {path}"
        )
    return path


def validate_columns(df: pd.DataFrame) -> None:
    """Ensure all 30 feature columns and the target Class column exist."""
    missing_cols = [col for col in EXPECTED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise DatasetValidationError(
            f"Dataset is missing required columns: {missing_cols}. "
            f"Expected columns: {EXPECTED_COLUMNS}"
        )


def load_and_validate_dataset(
    dataset_path: Path | str = DEFAULT_DATASET_PATH,
    drop_duplicates: bool = False,
) -> Tuple[pd.DataFrame, DataQualityReport]:
    """
    Load creditcard.csv, validate schema and numeric integrity, drop invalid records,
    and return the cleaned DataFrame along with a structured DataQualityReport.
    """
    path = check_dataset_exists(dataset_path)
    logger.info("Loading dataset from %s", path)

    try:
        df = pd.read_csv(path)
    except Exception as exc:
        raise DatasetValidationError(f"Failed to parse CSV file '{path}': {exc}") from exc

    if df.empty:
        raise DatasetValidationError(f"Dataset at '{path}' contains zero rows.")

    validate_columns(df)
    df = df[EXPECTED_COLUMNS].copy()
    raw_row_count = int(len(df))

    missing_by_col = {col: int(df[col].isna().sum()) for col in EXPECTED_COLUMNS}
    missing_total = int(sum(missing_by_col.values()))

    for col in FEATURE_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df[TARGET_COLUMN] = pd.to_numeric(df[TARGET_COLUMN], errors="coerce")
    df.replace([np.inf, -np.inf], np.nan, inplace=True)

    valid_mask = (
        df[EXPECTED_COLUMNS].notna().all(axis=1)
        & (df["Amount"] >= 0.0)
        & (df["Time"] >= 0.0)
        & (df[TARGET_COLUMN].isin([0, 1]))
    )
    invalid_records_dropped = int((~valid_mask).sum())
    if invalid_records_dropped > 0:
        logger.warning("Dropping %d invalid records during validation.", invalid_records_dropped)
    df = df.loc[valid_mask].copy()

    if df.empty:
        raise DatasetValidationError("No valid rows remained after cleaning invalid records.")

    df[TARGET_COLUMN] = df[TARGET_COLUMN].astype(int)

    duplicate_row_count = int(df.duplicated().sum())
    if drop_duplicates and duplicate_row_count > 0:
        logger.info("Dropping %d duplicate rows as requested.", duplicate_row_count)
        df = df.drop_duplicates().reset_index(drop=True)
    else:
        df = df.reset_index(drop=True)

    legitimate_count = int((df[TARGET_COLUMN] == 0).sum())
    fraudulent_count = int((df[TARGET_COLUMN] == 1).sum())
    if legitimate_count == 0 or fraudulent_count == 0:
        raise DatasetValidationError(
            "Dataset must contain both legitimate (Class=0) and fraudulent (Class=1) records. "
            f"Found Class=0: {legitimate_count}, Class=1: {fraudulent_count}."
        )

    clean_row_count = int(len(df))
    fraud_ratio = float(fraudulent_count / clean_row_count)
    imbalance_ratio = float(legitimate_count / fraudulent_count)

    report = DataQualityReport(
        dataset_path=str(path),
        raw_row_count=raw_row_count,
        clean_row_count=clean_row_count,
        column_count=len(EXPECTED_COLUMNS),
        missing_values_total=missing_total,
        missing_values_by_column={k: v for k, v in missing_by_col.items() if v > 0},
        duplicate_row_count=duplicate_row_count,
        invalid_records_dropped=invalid_records_dropped,
        legitimate_count=legitimate_count,
        fraudulent_count=fraudulent_count,
        fraud_ratio=fraud_ratio,
        imbalance_ratio_legit_to_fraud=imbalance_ratio,
    )
    return df, report
