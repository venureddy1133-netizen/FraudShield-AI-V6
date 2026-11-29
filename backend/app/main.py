"""FastAPI application entrypoint for FraudShield AI V6."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.database.session import init_db
from app.services.model_registry import registry
from app.utils.logging_config import logger


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("Starting FraudShield AI V6 backend...")
    init_db()
    registry.load_artifacts()
    yield
    logger.info("Shutting down FraudShield AI V6 backend.")


app = FastAPI(
    title="FraudShield AI V6 API",
    description=(
        "Credit Card Fraud Detection Platform with leakage-free chronological validation, "
        "Logistic Regression / Random Forest / XGBoost comparison, genuine SHAP explainability, "
        "and SQLite transaction persistence."
    ),
    version="6.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception):
    logger.exception("Unhandled API exception: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error while processing request."})


app.include_router(router)
