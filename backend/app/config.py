"""Centralized configuration and constants for FraudShield AI V6."""

from pathlib import Path
import os

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent

DATA_DIR = Path(os.getenv("FRAUDSHIELD_DATA_DIR", str(BACKEND_DIR / "data")))
MODELS_DIR = Path(os.getenv("FRAUDSHIELD_MODELS_DIR", str(BACKEND_DIR / "models")))
REPORTS_DIR = Path(os.getenv("FRAUDSHIELD_REPORTS_DIR", str(BACKEND_DIR / "reports")))
DATABASE_URL = os.getenv(
    "FRAUDSHIELD_DATABASE_URL",
    f"sqlite:///{(BACKEND_DIR / 'fraudshield.db').resolve()}",
)

DEFAULT_DATASET_PATH = DATA_DIR / "creditcard.csv"

PCA_FEATURES = [f"V{i}" for i in range(1, 29)]
FEATURE_COLUMNS = ["Time", *PCA_FEATURES, "Amount"]
TARGET_COLUMN = "Class"
EXPECTED_COLUMNS = [*FEATURE_COLUMNS, TARGET_COLUMN]

SUPPORTED_MODELS = ("logistic_regression", "random_forest", "xgboost")
MODEL_DISPLAY_NAMES = {
    "logistic_regression": "Logistic Regression",
    "random_forest": "Random Forest",
    "xgboost": "XGBoost",
}

DEFAULT_DECISION_THRESHOLD = float(os.getenv("FRAUDSHIELD_DEFAULT_THRESHOLD", "0.5"))
RANDOM_STATE = 42
TIME_HOLDOUT_FRACTION = 0.20
CV_FOLDS = 5

ATTRIBUTION_DISCLAIMER = (
    "SHAP values quantify how each input feature shifted this specific model's predicted "
    "log-odds or probability relative to the baseline dataset average. They measure model "
    "attribution—not real-world causation—and features V1–V28 are anonymized PCA components."
)
