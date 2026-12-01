import json
import joblib
import numpy as np
import pandas as pd

from pathlib import Path
from functools import lru_cache
from typing import Literal
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from .generate_dataset import (
    CLASSES,
    PLAYSTYLES,
    ALL_SQUADS,
    get_class_counts,
    get_squad_profile,
    ATTRIBUTES
)

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "squad_model.joblib"
METRICS_PATH = BASE_DIR / "metrics.json"

router = APIRouter(
    prefix="/api/ml",
    tags=["Machine Learning"]
)

GameClass = Literal[
    "Soldier",
    "Sniper",
    "Shield",
    "Ninja",
    "Trapper",
    "Medic",
    "Annihilator",
    "Liquidator",
    "Engineer"
]

Playstyle = Literal[
    "Balanced",
    "Aggressive",
    "Defensive",
    "Mobile",
    "Support",
    "Technical"
]


class PredictionRequest(BaseModel):
    enemy: list[GameClass] = Field(
        min_length=4,
        max_length=4
    )

    playstyle: Playstyle = "Balanced"


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise HTTPException(
            status_code=503,
            detail="Squad model is not trained"
        )

    return joblib.load(MODEL_PATH)


def build_features(squad, enemy, playstyle):
    features = {}

    allied_counts = get_class_counts(squad)
    enemy_counts = get_class_counts(enemy)

    for class_name in CLASSES:
        features[f"ally_{class_name.lower()}"] = (
            allied_counts[class_name]
        )

    for class_name in CLASSES:
        features[f"enemy_{class_name.lower()}"] = (
            enemy_counts[class_name]
        )

    for style in PLAYSTYLES:
        features[f"style_{style.lower()}"] = int(
            style == playstyle
        )

    return features


def format_profile(squad):
    profile = get_squad_profile(squad)

    return {
        attribute: round(float(value), 2)
        for attribute, value in zip(
            ATTRIBUTES,
            profile
        )
    }


@router.post("/predict")
def predict(request: PredictionRequest):
    model = load_model()

    enemy = request.enemy
    playstyle = request.playstyle

    samples = [
        build_features(
            squad,
            enemy,
            playstyle
        )
        for squad in ALL_SQUADS
    ]

    data = pd.DataFrame(samples)

    data = data.reindex(
        columns=model.feature_names_in_
    )

    predictions = model.predict(data)

    predictions = np.clip(
        predictions,
        0,
        100
    )

    ranked_indices = np.argsort(
        -predictions,
        kind="stable"
    )

    recommendations = []

    for rank, index in enumerate(
        ranked_indices[:3],
        start=1
    ):
        squad = list(ALL_SQUADS[index])

        recommendations.append({
            "rank": rank,
            "squad": squad,
            "score": round(
                float(predictions[index]),
                2
            ),
            "profile": format_profile(squad),
            "unique_classes": len(set(squad)),
            "class_counts": {
                name: count
                for name, count in
                get_class_counts(squad).items()
                if count > 0
            }
        })

    return {
        "algorithm": "Random Forest Regressor",
        "dataset_type": "Synthetic",
        "playstyle": playstyle,
        "squad_size": 4,
        "enemy_squad": enemy,
        "enemy_profile": format_profile(enemy),
        "evaluated_squads": len(ALL_SQUADS),
        "recommended_squad": recommendations[0]["squad"],
        "recommendation_score": recommendations[0]["score"],
        "recommendations": recommendations
    }


@router.get("/metrics")
def get_metrics():
    if not METRICS_PATH.exists():
        raise HTTPException(
            status_code=404,
            detail="Model metrics not found"
        )

    with open(
        METRICS_PATH,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


@router.get("/configuration")
def get_configuration():
    return {
        "classes": CLASSES,
        "playstyles": list(PLAYSTYLES.keys()),
        "squad_size": 4,
        "duplicates_allowed": True,
        "possible_squads": len(ALL_SQUADS)
    }


@router.get("/health")
def health():
    model = load_model()

    return {
        "status": "online",
        "algorithm": "Random Forest Regressor",
        "available_classes": len(CLASSES),
        "available_playstyles": len(PLAYSTYLES),
        "squad_size": 4,
        "possible_squads": len(ALL_SQUADS),
        "input_features": int(model.n_features_in_),
        "estimators": model.n_estimators,
        "duplicates_allowed": True
    }