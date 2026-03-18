from __future__ import annotations

from models.history_model import delete_prediction, get_predictions, update_prediction
from models.prediction_model import predict_delivery


def fetch_prediction_history():
    return get_predictions()


def remove_prediction_record(prediction_id: int):
    delete_prediction(prediction_id)


def edit_prediction_record(prediction_id: int, updated_input: dict):
    # Get new prediction based on updated fields
    prediction, probability = predict_delivery(updated_input)
    # Add prediction results to the record for database update
    updated_input["prediction"] = prediction
    updated_input["delayed_probability"] = probability
    update_prediction(prediction_id, updated_input)
    return prediction, probability