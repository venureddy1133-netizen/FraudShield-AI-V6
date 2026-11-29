"""STRICTLY ISOLATED Synthetic Rule-Based Behavioral Risk Simulation Module.

The real Kaggle Credit Card Fraud dataset (creditcard.csv) contains ONLY anonymized
PCA features V1–V28, Time, and Amount. This module exists solely as a clearly labeled,
isolated conceptual demonstration and is NEVER mixed into real ML evaluation.
"""

from __future__ import annotations

from typing import Any, Dict, List


def simulate_behavioral_risk_rules(
    amount_usd: float,
    distance_from_home_km: float,
    transactions_last_hour: int,
    is_new_device: bool,
    is_card_not_present: bool,
) -> Dict[str, Any]:
    triggered_rules: List[Dict[str, Any]] = []
    heuristic_score = 0.0

    if distance_from_home_km > 500:
        heuristic_score += 0.30
        triggered_rules.append({"rule": "Impossible/long-distance travel (>500 km)", "weight": 0.30})
    if transactions_last_hour >= 5:
        heuristic_score += 0.25
        triggered_rules.append({"rule": "High transaction velocity (>=5 tx/hour)", "weight": 0.25})
    if amount_usd >= 1500:
        heuristic_score += 0.20
        triggered_rules.append({"rule": "Elevated ticket amount (>=$1,500)", "weight": 0.20})
    if is_new_device:
        heuristic_score += 0.15
        triggered_rules.append({"rule": "Unrecognized device fingerprint", "weight": 0.15})
    if is_card_not_present:
        heuristic_score += 0.10
        triggered_rules.append({"rule": "Card-not-present channel", "weight": 0.10})

    capped_score = round(min(heuristic_score, 1.0), 4)
    return {
        "is_synthetic_simulation": True,
        "disclaimer": (
            "SYNTHETIC SIMULATION ONLY: This heuristic score is separate from the real "
            "creditcard.csv ML models and is never included in real model metrics."
        ),
        "heuristic_risk_score": capped_score,
        "simulated_decision": "REVIEW" if capped_score >= 0.50 else "LOW_RISK",
        "triggered_rules": triggered_rules,
    }
