"""Model loading, in-memory caching, SHAP explainer caching, and artifact management."""

from __future__ import annotations

import json
from pathlib import Path
from threading import RLock
from typing import Any, Dict, List, Optional

import joblib

from app.config import DEFAULT_DECISION_THRESHOLD, MODELS_DIR, REPORTS_DIR, SUPPORTED_MODELS
from app.ml.explainability import build_shap_explainer
from app.utils.logging_config import logger


class ModelsNotTrainedError(RuntimeError):
    """Raised when scoring or evaluation endpoints are called before models are trained."""


class ModelRegistry:
    def __init__(self, models_dir: Path | str = MODELS_DIR, reports_dir: Path | str = REPORTS_DIR) -> None:
        self.models_dir = Path(models_dir)
        self.reports_dir = Path(reports_dir)
        self._lock = RLock()

        self.preprocessor: Any = None
        self.shap_background: Any = None
        self.models: Dict[str, Any] = {}
        self.explainers: Dict[str, Any] = {}
        self.metadata: Optional[Dict[str, Any]] = None
        self.metrics: Optional[Dict[str, Any]] = None
        self.eda_overview: Optional[Dict[str, Any]] = None
        self.shap_global: Optional[Dict[str, Any]] = None
        self.holdout_samples: Optional[Dict[str, Any]] = None

    @property
    def is_loaded(self) -> bool:
        return self.preprocessor is not None and len(self.models) > 0 and self.metadata is not None

    @property
    def recommended_model_id(self) -> Optional[str]:
        return self.metadata.get("recommended_model") if self.metadata else None

    def loaded_model_ids(self) -> List[str]:
        return list(self.models.keys())

    def _read_json(self, path: Path) -> Optional[Dict[str, Any]]:
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def load_artifacts(self) -> bool:
        with self._lock:
            preprocessor_path = self.models_dir / "preprocessor.joblib"
            metadata_path = self.models_dir / "model_metadata.json"
            background_path = self.models_dir / "shap_background.joblib"

            if not (preprocessor_path.exists() and metadata_path.exists() and background_path.exists()):
                logger.info("Trained artifacts not found in %s. Run `python -m app.ml.train`.", self.models_dir)
                self.preprocessor = None
                self.models = {}
                self.explainers = {}
                self.metadata = None
                return False

            self.preprocessor = joblib.load(preprocessor_path)
            self.shap_background = joblib.load(background_path)
            self.metadata = self._read_json(metadata_path)
            self.metrics = self._read_json(self.reports_dir / "metrics.json")
            self.eda_overview = self._read_json(self.reports_dir / "eda_overview.json")
            self.shap_global = self._read_json(self.reports_dir / "shap_global.json")
            self.holdout_samples = self._read_json(self.reports_dir / "sample_holdout_transactions.json")

            loaded_models: Dict[str, Any] = {}
            loaded_explainers: Dict[str, Any] = {}
            for model_id in SUPPORTED_MODELS:
                artifact_path = self.models_dir / f"{model_id}.joblib"
                if artifact_path.exists():
                    est = joblib.load(artifact_path)
                    loaded_models[model_id] = est
                    loaded_explainers[model_id] = build_shap_explainer(model_id, est, self.shap_background)

            self.models = loaded_models
            self.explainers = loaded_explainers
            logger.info("Loaded %d models into registry: %s", len(self.models), list(self.models.keys()))
            return self.is_loaded

    def resolve_model_id(self, requested_model_id: Optional[str] = None) -> str:
        if not self.is_loaded:
            raise ModelsNotTrainedError(
                "No trained models are currently loaded. Place creditcard.csv in backend/data/ "
                "and run `python -m app.ml.train` or call POST /admin/retrain."
            )
        target = requested_model_id or self.recommended_model_id
        if target not in self.models:
            raise KeyError(f"Model '{target}' is not available. Available models: {list(self.models.keys())}")
        return target

    def get_default_threshold(self, model_id: str) -> float:
        if self.metadata and model_id in self.metadata.get("models", {}):
            return float(self.metadata["models"][model_id].get("recommended_threshold", DEFAULT_DECISION_THRESHOLD))
        return DEFAULT_DECISION_THRESHOLD

    def get_model_and_explainer(self, requested_model_id: Optional[str] = None):
        model_id = self.resolve_model_id(requested_model_id)
        return model_id, self.models[model_id], self.explainers[model_id], self.preprocessor

    def get_shap_plot_path(self, model_id: str) -> Path:
        return self.reports_dir / f"shap_summary_{model_id}.png"


registry = ModelRegistry()
