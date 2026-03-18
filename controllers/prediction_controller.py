from __future__ import annotations

from models.history_model import save_prediction
from models.prediction_model import load_metadata, predict_delivery


def get_prediction_options() -> dict:
    return load_metadata()


def make_prediction(input_data: dict) -> tuple[str, float]:
    prediction, probability = predict_delivery(input_data)
    save_prediction({
        **input_data,
        "prediction": prediction,
        "delayed_probability": probability,
    })
    return prediction, probability