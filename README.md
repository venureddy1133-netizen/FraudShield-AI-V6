# FraudShield AI V6 — Credit Card Fraud Detection Platform

An end-to-end machine learning, backend engineering, and interactive analytics platform for credit card fraud detection built for local Apple Silicon (Mac M1) execution with Python, FastAPI, Scikit-learn, XGBoost, SHAP, SQLite, and React.

> **Engineering Scope Notice:** FraudShield AI V6 is a genuine, testable ML engineering portfolio application. It is **not** intended or certified as a PCI-DSS compliant production payment gateway.

---

## Architecture Overview

```mermaid
flowchart LR
    CSV["Kaggle creditcard.csv\n(284,807 tx · 0.172% fraud)"] --> DL["Data Loader & Validator\n(Schema, NaN, Duplicates)"]
    DL --> EDA["EDA Engine\n(Class, Time, Amount, Corr)"]
    DL --> SPLIT["Chronological Time Holdout\n(80% Early / 20% Future)"]
    SPLIT --> PREP["Train-Only RobustScaler\n(Zero Data Leakage)"]
    PREP --> TRAIN["Model Training + Stratified CV\n(Logistic Reg · Random Forest · XGBoost)"]
    TRAIN --> EVAL["PR-AUC / ROC-AUC / F1 / FPR / FNR\n& Model Selection"]
    TRAIN --> SHAP["Genuine SHAP Explainers\n(LinearExplainer & TreeExplainer)"]
    TRAIN --> ART["Local Artifacts\n(models/*.joblib & reports/*.json)"]

    ART --> API["FastAPI REST Backend\n(Model Registry + Scoring Engine)"]
    API <--> DB["SQLite + SQLAlchemy\n(Transactions & Training Audit)"]
    UI["React + Vite + Tailwind\nRecharts + Framer Motion"] <--> API
```

---

## Technology Stack

| Layer | Technologies |
|---|---|
| **Machine Learning** | Python 3.11+, Pandas, NumPy, Scikit-learn, XGBoost, SHAP, Joblib, Matplotlib |
| **Backend API** | FastAPI, Uvicorn, Pydantic v2, Python-Multipart |
| **Persistence** | SQLite, SQLAlchemy |
| **Frontend** | React 18, Vite, Tailwind CSS, Recharts, Lucide React, Framer Motion |
| **Testing** | Pytest, FastAPI TestClient, HTTPX, Vite Production Build |

---

## Dataset & Attribution

- **Source:** [Kaggle — Credit Card Fraud Detection (ULB Machine Learning Group)](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud)
- **Characteristics:** 284,807 transactions across 48 hours; 492 fraudulent transactions (`0.1727%`, ~578:1 imbalance); 30 numeric input features (`Time`, PCA-anonymized `V1`–`V28`, `Amount`) and binary target `Class` (`0` = legitimate, `1` = fraudulent).
- **Attribution:** Andrea Dal Pozzolo, Olivier Caelen, Reid A. Johnson, and Gianluca Bontempi (2015), *Calibrating Probability with Undersampling for Unbalanced Classification*, IEEE SSCI.
- **Privacy Fidelity:** Because `V1`–`V28` are anonymized PCA projections, the core ML engine does not fabricate customer names, merchant identities, or locations. A separate, explicitly labeled heuristic module (`backend/app/services/synthetic_demo.py`) is isolated from all real ML evaluation.

---

## Apple Silicon (Mac M1) Installation & Setup

> **Prerequisite for XGBoost on macOS arm64:** Install OpenMP once via Homebrew:
> ```bash
> brew install libomp
> ```

### 1. Place the Real Dataset

1. Download `creditcard.csv` from [Kaggle](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud).
2. Save the extracted CSV file to `backend/data/creditcard.csv`.

### 2. Backend Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Train & Evaluate All Models

```bash
python -m app.ml.train
```

### 4. Start the FastAPI Server

```bash
uvicorn app.main:app --reload --port 8000
```

- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

### 5. Frontend Setup & Launch

```bash
cd frontend
npm install
npm run dev
```

- **Dashboard URL:** `http://127.0.0.1:5173`

---

## Testing & Verification Commands

```bash
# Backend automated suite
cd backend && source .venv/bin/activate && pytest -v

# Frontend production build verification
cd frontend && npm run build
```

---

## Model Evaluation Results (Populated After Local Training)

After running `python -m app.ml.train` on `creditcard.csv`, record your generated holdout results from `backend/reports/metrics.json`:

| Model | PR-AUC (Primary) | ROC-AUC | Precision | Recall | F1-Score | FPR | FNR | Threshold |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Logistic Regression | _run training_ | _run training_ | _run training_ | _run training_ | _run training_ | _run training_ | _run training_ | _run training_ |
| Random Forest | _run training_ | _run training_ | _run training_ | _run training_ | _run training_ | _run training_ | _run training_ | _run training_ |
| XGBoost | _run training_ | _run training_ | _run training_ | _run training_ | _run training_ | _run training_ | _run training_ | _run training_ |

---

## Screenshots

<img width="1440" height="900" alt="Screenshot 2026-11-28 at 10 33 14 PM" src="https://github.com/user-attachments/assets/6633c39e-93f8-44d9-91a1-ab4b10d8e1ea" />
<img width="1440" height="900" alt="Screenshot 2026-11-28 at 10 33 50 PM" src="https://github.com/user-attachments/assets/1ccb3a92-ba1f-4327-9c5b-c23be3979079" />
<img width="1440" height="900" alt="Screenshot 2026-11-28 at 10 34 25 PM" src="https://github.com/user-attachments/assets/6575fd96-a1d5-4834-9ace-d1062694a5e8" />
<img width="1440" height="900" alt="Screenshot 2026-11-28 at 10 34 33 PM" src="https://github.com/user-attachments/assets/350e5e4a-2b7d-423c-b026-a9ce1f164ae8" />
<img width="1440" height="900" alt="Screenshot 2026-11-28 at 10 34 57 PM" src="https://github.com/user-attachments/assets/6b30bfa8-5405-4390-90db-6cfe0690088f" />
<img width="1440" height="900" alt="Screenshot 2026-11-28 at 10 35 15 PM" src="https://github.com/user-attachments/assets/e0735719-80d1-45a5-ae61-c1784c04c309" />





---

## Limitations & Future Improvements

- **Anonymized PCA Features (`V1`–`V28`):** Cannot be mapped back to merchant, cardholder, or geographic fields.
- **48-Hour Horizon:** Does not capture multi-month seasonality or long-term drift.
- **Attribution vs. Causation:** SHAP explains model attribution, not real-world causal fraud proof.
- **Future Work:** Isotonic/Platt probability calibration, cost-sensitive threshold tuning, async training workers, and live PSI/KS drift alerts.

## GitHub Topics

`machine-learning`, `fraud-detection`, `python`, `fastapi`, `react`, `scikit-learn`, `xgboost`, `shap`, `data-science`, `fintech`

## License

MIT License — see [LICENSE](LICENSE).
