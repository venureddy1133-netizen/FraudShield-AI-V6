import io
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.config import FEATURE_COLUMNS
from app.database.session import get_db
from app.main import app
from app.services.model_registry import registry


@pytest.fixture()
def api_client(trained_artifacts, temp_db_session):
    _session, SessionMaker = temp_db_session

    def override_get_db():
        db = SessionMaker()
        try:
            yield db
        finally:
            db.close()

    orig_models_dir = registry.models_dir
    orig_reports_dir = registry.reports_dir
    registry.models_dir = trained_artifacts["models_dir"]
    registry.reports_dir = trained_artifacts["reports_dir"]
    registry.load_artifacts()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()
    registry.models_dir = orig_models_dir
    registry.reports_dir = orig_reports_dir


def test_health_models_metrics_overview_endpoints(api_client: TestClient):
    assert api_client.get("/health").json()["status"] == "ok"
    assert len(api_client.get("/models").json()["models"]) == 3
    assert "xgboost" in api_client.get("/metrics").json()["models"]
    assert api_client.get("/analytics/overview").json()["eda"]["dataset_summary"]["total_transactions"] == 360


def test_predict_legitimate_and_fraud_pathways_and_db_persistence(api_client: TestClient, trained_artifacts):
    df = pd.read_csv(trained_artifacts["csv_path"])
    legit_features = df[df["Class"] == 0][FEATURE_COLUMNS].iloc[0].to_dict()
    fraud_features = df[df["Class"] == 1][FEATURE_COLUMNS].iloc[0].to_dict()

    legit_res = api_client.post("/predict", json={"features": legit_features, "threshold": 0.5}).json()
    fraud_res = api_client.post("/predict", json={"features": fraud_features, "threshold": 0.5}).json()
    assert legit_res["decision"] == "LOW_RISK"
    assert fraud_res["decision"] == "REVIEW"
    assert fraud_res["fraud_probability"] > legit_res["fraud_probability"]

    assert api_client.get("/transactions").json()["total"] >= 2
    tx_id = fraud_res["transaction_id"]
    assert api_client.get(f"/transactions/{tx_id}").status_code == 200
    assert len(api_client.get(f"/explanations/{tx_id}").json()["all_contributions"]) == len(FEATURE_COLUMNS)


def test_batch_csv_prediction_and_error_handling(api_client: TestClient, trained_artifacts):
    df = pd.read_csv(trained_artifacts["csv_path"])
    batch_df = pd.concat(
        [df[df["Class"] == 0][FEATURE_COLUMNS].head(3), df[df["Class"] == 1][FEATURE_COLUMNS].head(2)],
        ignore_index=True,
    )
    csv_buf = io.StringIO()
    batch_df.to_csv(csv_buf, index=False)

    files = {"file": ("batch_sample.csv", csv_buf.getvalue().encode("utf-8"), "text/csv")}
    batch_res = api_client.post("/predict/batch?threshold=0.5", files=files).json()
    assert batch_res["valid_rows_scored"] == 5
    assert batch_res["review_count"] >= 1
    assert api_client.get("/transactions/nonexistent-id").status_code == 404
