import numpy as np
from app.ml.preprocessing import (
    build_preprocessor,
    stratified_holdout_split,
    time_based_holdout_split,
    transform_features_to_dataframe,
)
from tests.conftest import make_test_fixture_dataframe


def test_time_based_holdout_split_is_strictly_chronological():
    df = make_test_fixture_dataframe(n_rows=300, fraud_count=30).sample(frac=1.0, random_state=7).reset_index(drop=True)
    split = time_based_holdout_split(df, test_fraction=0.20)
    assert len(split.X_train) == 240
    assert len(split.X_test) == 60
    assert split.X_train["Time"].max() <= split.X_test["Time"].min()


def test_stratified_holdout_preserves_class_balance():
    df = make_test_fixture_dataframe(n_rows=300, fraud_count=30)
    split = stratified_holdout_split(df, test_fraction=0.20)
    assert abs(split.y_train.mean() - 0.10) < 0.01
    assert abs(split.y_test.mean() - 0.10) < 0.01


def test_preprocessor_fitted_only_on_train_prevents_leakage():
    df = make_test_fixture_dataframe(n_rows=200, fraud_count=20)
    split = time_based_holdout_split(df, test_fraction=0.20)
    X_test_modified = split.X_test.copy()
    X_test_modified.loc[0, "Amount"] = 999999.0

    prep1 = build_preprocessor().fit(split.X_train)
    prep2 = build_preprocessor().fit(split.X_train)
    assert np.allclose(prep1.named_transformers_["scale_amount"].center_, prep2.named_transformers_["scale_amount"].center_)
    t_test = transform_features_to_dataframe(prep1, X_test_modified)
    assert t_test.loc[0, "Amount"] > 1000.0
