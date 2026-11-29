"""Leakage-free dataset splitting and feature preprocessing utilities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import RobustScaler

from app.config import (
    CV_FOLDS,
    FEATURE_COLUMNS,
    PCA_FEATURES,
    RANDOM_STATE,
    TARGET_COLUMN,
    TIME_HOLDOUT_FRACTION,
)


@dataclass
class SplitData:
    X_train: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_test: pd.Series
    split_strategy: str
    train_time_range: Tuple[float, float]
    test_time_range: Tuple[float, float]


def build_preprocessor() -> ColumnTransformer:
    """Scale Time and Amount using RobustScaler (fitted on train only); passthrough V1–V28."""
    return ColumnTransformer(
        transformers=[
            ("scale_time", RobustScaler(), ["Time"]),
            ("passthrough_pca", "passthrough", PCA_FEATURES),
            ("scale_amount", RobustScaler(), ["Amount"]),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def time_based_holdout_split(df: pd.DataFrame, test_fraction: float = TIME_HOLDOUT_FRACTION) -> SplitData:
    if not 0.05 <= test_fraction <= 0.50:
        raise ValueError("test_fraction must be between 0.05 and 0.50.")
    df_sorted = df.sort_values("Time", kind="mergesort").reset_index(drop=True)
    split_idx = int(len(df_sorted) * (1.0 - test_fraction))
    train_df = df_sorted.iloc[:split_idx].copy()
    test_df = df_sorted.iloc[split_idx:].copy()
    if train_df[TARGET_COLUMN].nunique() < 2 or test_df[TARGET_COLUMN].nunique() < 2:
        raise ValueError("Chronological holdout split did not contain both classes in train and test sets.")
    return SplitData(
        X_train=train_df[FEATURE_COLUMNS].reset_index(drop=True),
        X_test=test_df[FEATURE_COLUMNS].reset_index(drop=True),
        y_train=train_df[TARGET_COLUMN].reset_index(drop=True),
        y_test=test_df[TARGET_COLUMN].reset_index(drop=True),
        split_strategy=f"chronological_time_holdout_{int((1 - test_fraction) * 100)}_{int(test_fraction * 100)}",
        train_time_range=(float(train_df["Time"].min()), float(train_df["Time"].max())),
        test_time_range=(float(test_df["Time"].min()), float(test_df["Time"].max())),
    )


def stratified_holdout_split(
    df: pd.DataFrame,
    test_fraction: float = TIME_HOLDOUT_FRACTION,
    random_state: int = RANDOM_STATE,
) -> SplitData:
    X_train, X_test, y_train, y_test = train_test_split(
        df[FEATURE_COLUMNS], df[TARGET_COLUMN],
        test_size=test_fraction, stratify=df[TARGET_COLUMN], random_state=random_state,
    )
    return SplitData(
        X_train=X_train.reset_index(drop=True),
        X_test=X_test.reset_index(drop=True),
        y_train=y_train.reset_index(drop=True),
        y_test=y_test.reset_index(drop=True),
        split_strategy=f"stratified_holdout_{int((1 - test_fraction) * 100)}_{int(test_fraction * 100)}",
        train_time_range=(float(X_train["Time"].min()), float(X_train["Time"].max())),
        test_time_range=(float(X_test["Time"].min()), float(X_test["Time"].max())),
    )


def get_stratified_cv(n_splits: int = CV_FOLDS, random_state: int = RANDOM_STATE) -> StratifiedKFold:
    return StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=random_state)


def transform_features_to_dataframe(preprocessor: ColumnTransformer, X: pd.DataFrame) -> pd.DataFrame:
    transformed = preprocessor.transform(X[FEATURE_COLUMNS])
    return pd.DataFrame(np.asarray(transformed, dtype=np.float64), columns=FEATURE_COLUMNS)
