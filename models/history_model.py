from __future__ import annotations

from datetime import datetime

import pandas as pd

from models.db import execute, insert_dataframe, query_df


def save_prediction(record: dict) -> None:
    row = pd.DataFrame([{**record, "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}])
    insert_dataframe("predictions", row)


def get_predictions() -> pd.DataFrame:
    return query_df("SELECT * FROM predictions ORDER BY id DESC")


def delete_prediction(prediction_id: int) -> None:
    execute("DELETE FROM predictions WHERE id = ?", (prediction_id,))


def update_prediction(prediction_id: int, updated_record: dict) -> None:
    """Update a prediction record with the given fields."""
    set_clause = ", ".join([f"{key} = ?" for key in updated_record.keys()])
    values = list(updated_record.values())
    values.append(prediction_id)
    execute(f"UPDATE predictions SET {set_clause} WHERE id = ?", tuple(values))