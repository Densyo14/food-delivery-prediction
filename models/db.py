# models/db.py
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

# Base directory of the project (two levels up from this file)
BASE_DIR = Path(__file__).resolve().parent.parent

# Path to the CSV dataset – adjust if your file is named differently
DATASET_PATH = BASE_DIR / "data" / "food_delivery_dataset.csv"

# Path to the SQLite database file
DB_PATH = BASE_DIR / "predictions.db"


def get_connection() -> sqlite3.Connection:
    """Return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def execute(query: str, params: tuple = ()) -> None:
    """Execute a query (no return)."""
    with get_connection() as conn:
        conn.execute(query, params)
        conn.commit()


def insert_dataframe(table_name: str, df: pd.DataFrame) -> None:
    """Insert a pandas DataFrame into the specified table."""
    with get_connection() as conn:
        df.to_sql(table_name, conn, if_exists="append", index=False)


def query_df(query: str, params: tuple = ()) -> pd.DataFrame:
    """Execute a query and return results as a DataFrame."""
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)


def init_db() -> None:
    """Create necessary tables if they don't exist."""
    # Predictions table
    execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            gender TEXT,
            age_group TEXT,
            city TEXT,
            restaurant_name TEXT,
            dish_name TEXT,
            category TEXT,
            quantity INTEGER,
            price REAL,
            payment_method TEXT,
            order_frequency INTEGER,
            loyalty_points INTEGER,
            churned INTEGER,
            rating INTEGER,
            order_month INTEGER,
            order_dayofweek INTEGER,
            signup_age_days INTEGER,
            days_since_last_order INTEGER,
            prediction TEXT,
            delayed_probability REAL,
            created_at TEXT
        )
    """)

    # Training runs table
    execute("""
        CREATE TABLE IF NOT EXISTS training_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            best_model_name TEXT,
            logistic_accuracy REAL,
            logistic_precision REAL,
            logistic_recall REAL,
            logistic_f1 REAL,
            logistic_roc_auc REAL,
            rf_accuracy REAL,
            rf_precision REAL,
            rf_recall REAL,
            rf_f1 REAL,
            rf_roc_auc REAL,
            trained_at TEXT
        )
    """)


def initialize_database() -> None:
    """Initialize database tables (called from app.py)."""
    init_db()  # already called at module level, but safe to call again


def import_dataset_if_needed() -> None:
    """
    Import CSV dataset into 'orders' table if the table doesn't exist or is empty.
    Called from app.py to ensure dashboard data is available.
    """
    # Check if orders table exists and has rows
    try:
        count_df = query_df("SELECT COUNT(*) as cnt FROM orders")
        if count_df.iloc[0]['cnt'] > 0:
            return  # Already imported
    except Exception:
        # Table doesn't exist – we'll create it
        pass

    # Load CSV
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found at {DATASET_PATH}")

    df = pd.read_csv(DATASET_PATH)
    # Clean column names (remove extra spaces) – matches load_raw_dataset behavior
    df.columns = [c.strip() for c in df.columns]

    # Write the entire DataFrame to the 'orders' table
    with get_connection() as conn:
        df.to_sql('orders', conn, if_exists='replace', index=False)

    print(f"Imported {len(df)} rows into 'orders' table.")  # Optional feedback


# Initialize the database when the module is first imported
init_db()