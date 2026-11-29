import joblib
import numpy as np
import pandas as pd

from app.config import FEATURE_COLUMNS, SUPPORTED_MODELS
from app.ml.preprocessing import transform_features_to_dataframe


def test_all_three_models_trained_and_serialized(trained_artifacts):
    models_dir = trained_artifacts["models_dir"]
    reports_dir = trained_artifacts["reports_dir"]
    assert (models_dir / "preprocessor.joblib").exists()
    assert (models_dir / "model_metadata.json").exists()
    assert (reports_dir / "metrics.json").exists()
    for model_id in SUPPORTED_MODELS:
        assert (models_dir / f"{model_id}.joblib").exists()


def test_metrics_and_probability_range(trained_artifacts):
    result = trained_artifacts["result"]
    metrics_models = result["metrics"]["models"]
    assert set(metrics_models.keys()) == set(SUPPORTED_MODELS)
    for model_id, m in metrics_models.items():
        for k in ("precision", "recall", "f1_score", "roc_auc", "pr_auc", "false_positive_rate", "false_negative_rate"):
            assert 0.0 <= m[k] <= 1.0

    models_dir = trained_artifacts["models_dir"]
    preprocessor = joblib.load(models_dir / "preprocessor.joblib")
    df = pd.read_csv(trained_artifacts["csv_path"])
    X_scaled = transform_features_to_dataframe(preprocessor, df[FEATURE_COLUMNS].head(20))
    for model_id in SUPPORTED_MODELS:
        est = joblib.load(models_dir / f"{model_id}.joblib")
        probs = est.predict_proba(X_scaled)[:, 1]
        assert np.all((probs >= 0.0) & (probs <= 1.0))
