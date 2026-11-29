import joblib
import numpy as np
import pandas as pd

from app.config import FEATURE_COLUMNS, SUPPORTED_MODELS
from app.ml.explainability import build_shap_explainer, compute_shap_values, format_single_transaction_explanation
from app.ml.preprocessing import transform_features_to_dataframe


def test_genuine_shap_explainers_for_all_models(trained_artifacts):
    models_dir = trained_artifacts["models_dir"]
    preprocessor = joblib.load(models_dir / "preprocessor.joblib")
    background = joblib.load(models_dir / "shap_background.joblib")

    df = pd.read_csv(trained_artifacts["csv_path"])
    sample_raw = pd.concat(
        [df[df["Class"] == 1][FEATURE_COLUMNS].iloc[[0]], df[df["Class"] == 0][FEATURE_COLUMNS].iloc[[0]]],
        ignore_index=True,
    )
    sample_scaled = transform_features_to_dataframe(preprocessor, sample_raw)

    for model_id in SUPPORTED_MODELS:
        est = joblib.load(models_dir / f"{model_id}.joblib")
        explainer = build_shap_explainer(model_id, est, background)
        shap_matrix, base_value = compute_shap_values(explainer, sample_scaled)
        assert shap_matrix.shape == (2, len(FEATURE_COLUMNS))
        assert np.isfinite(shap_matrix).all()
        assert np.sum(np.abs(shap_matrix)) > 0.0

        formatted = format_single_transaction_explanation(
            shap_row=shap_matrix[0],
            raw_feature_values=sample_raw.iloc[0].to_dict(),
            base_value=base_value,
            model_id=model_id,
            top_n=8,
        )
        assert len(formatted["top_contributions"]) == 8
        assert "not real-world causation" in formatted["attribution_disclaimer"]
