from pathlib import Path
import pandas as pd
import pytest

from app.ml.data_loader import DatasetNotFoundError, DatasetValidationError, load_and_validate_dataset
from tests.conftest import make_test_fixture_dataframe


def test_load_valid_dataset(test_csv_path: Path):
    df, report = load_and_validate_dataset(test_csv_path)
    assert len(df) == 360
    assert report.fraudulent_count == 36
    assert report.legitimate_count == 324


def test_missing_dataset_raises_clear_error(tmp_path: Path):
    with pytest.raises(DatasetNotFoundError) as exc_info:
        load_and_validate_dataset(tmp_path / "does_not_exist.csv")
    assert "kaggle.com/datasets/mlg-ulb/creditcardfraud" in str(exc_info.value)


def test_missing_required_columns_raises_validation_error(tmp_path: Path):
    bad_csv = tmp_path / "bad_cols.csv"
    pd.DataFrame({"Time": [1.0, 2.0], "Amount": [10.0, 20.0], "Class": [0, 1]}).to_csv(bad_csv, index=False)
    with pytest.raises(DatasetValidationError):
        load_and_validate_dataset(bad_csv)


def test_invalid_records_and_duplicates_handled(tmp_path: Path):
    df = make_test_fixture_dataframe(n_rows=100, fraud_count=10)
    df.loc[0, "V1"] = None
    df.loc[1, "Amount"] = -50.0
    df.loc[2, "Class"] = 9
    df = pd.concat([df, df.iloc[[10]]], ignore_index=True)

    dirty_csv = tmp_path / "dirty.csv"
    df.to_csv(dirty_csv, index=False)

    clean_df, report = load_and_validate_dataset(dirty_csv, drop_duplicates=False)
    assert report.invalid_records_dropped == 3
    assert report.duplicate_row_count == 1
    assert len(clean_df) == 98

    dedup_df, _ = load_and_validate_dataset(dirty_csv, drop_duplicates=True)
    assert len(dedup_df) == 97
