from __future__ import annotations

from models.db import query_df
from models.prediction_model import get_processed_dataset, load_metadata
from models.history_model import get_predictions


def get_dashboard_data() -> dict:
    dataset_df = get_processed_dataset()
    history_df = get_predictions()
    metadata = load_metadata()

    status_counts = dataset_df["delivery_status"].value_counts(dropna=False)
    delayed_orders = int(status_counts.get("Delayed", 0))
    delivered_orders = int(status_counts.get("Delivered", 0))
    cancelled_orders = int(status_counts.get("Cancelled", 0))

    top_restaurants = query_df(
        """
        SELECT restaurant_name, COUNT(*) AS total_orders
        FROM orders
        GROUP BY restaurant_name
        ORDER BY total_orders DESC
        LIMIT 10
        """
    )

    # Fixed query: removed JOIN to non-existent customers table
    city_summary = query_df(
        """
        SELECT city,
               COUNT(*) AS total_orders,
               ROUND(AVG(price), 2) AS avg_price,
               ROUND(AVG(rating), 2) AS avg_rating
        FROM orders
        WHERE city IS NOT NULL
        GROUP BY city
        ORDER BY total_orders DESC
        LIMIT 10
        """
    )

    return {
        "dataset_df": dataset_df,
        "history_df": history_df,
        "metrics": metadata["metrics"],
        "best_model_name": metadata["best_model_name"],
        "total_dataset_orders": int(len(dataset_df)),
        "delayed_orders": delayed_orders,
        "delivered_orders": delivered_orders,
        "cancelled_orders": cancelled_orders,
        "total_predictions": int(len(history_df)),
        "delay_rate": round((delayed_orders / max(delayed_orders + delivered_orders, 1)) * 100, 2),
        "top_restaurants": top_restaurants,
        "city_summary": city_summary,
    }