from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from models.db import DATASET_PATH, execute, insert_dataframe, query_df

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "trained_model"
MODEL_FILE = MODEL_DIR / "best_model.joblib"
META_FILE = MODEL_DIR / "model_metadata.joblib"

# Only the features requested by professor
FEATURE_COLUMNS = [
    "city",
    "restaurant_name",
    "dish_name",
    "quantity",
    "order_month",
    "order_dayofweek",
]

CATEGORICAL_FEATURES = ["city", "restaurant_name", "dish_name"]
NUMERICAL_FEATURES = ["quantity", "order_month", "order_dayofweek"]


def load_raw_dataset() -> pd.DataFrame:
    df = pd.read_csv(DATASET_PATH)
    df.columns = [c.strip() for c in df.columns]
    return df


def preprocess_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for date_col in ["signup_date", "order_date", "last_order_date", "rating_date"]:
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

    # Still convert numeric columns for robustness, even if we won't use all
    for num_col in ["quantity", "price", "order_frequency", "loyalty_points", "rating"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

    df["churned"] = (
        df["churned"].astype(str).str.strip().str.lower().map(
            {"yes": 1, "no": 0, "1": 1, "0": 0, "true": 1, "false": 0}
        ).fillna(0).astype(int)
    )

    df = df.rename(columns={"age": "age_group"})

    reference_date = pd.Timestamp(datetime.now().date())
    df["order_month"] = df["order_date"].dt.month.fillna(1).astype(int)
    df["order_dayofweek"] = df["order_date"].dt.dayofweek.fillna(0).astype(int)
    df["signup_age_days"] = (reference_date - df["signup_date"]).dt.days
    df["days_since_last_order"] = (reference_date - df["last_order_date"]).dt.days
    df["signup_age_days"] = df["signup_age_days"].fillna(df["signup_age_days"].median()).clip(lower=0)
    df["days_since_last_order"] = df["days_since_last_order"].fillna(df["days_since_last_order"].median()).clip(lower=0)
    df["delivery_status"] = df["delivery_status"].astype(str).str.strip()
    return df


def get_processed_dataset() -> pd.DataFrame:
    return preprocess_dataset(load_raw_dataset())


def _build_preprocessor() -> ColumnTransformer:
    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    return ColumnTransformer([
        ("cat", categorical_pipeline, CATEGORICAL_FEATURES),
        ("num", numerical_pipeline, NUMERICAL_FEATURES),
    ])


def train_and_save_models() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    df = get_processed_dataset()
    train_df = df[df["delivery_status"].isin(["Delayed", "Delivered"])].copy()
    train_df["target"] = train_df["delivery_status"].map({"Delivered": 0, "Delayed": 1}).astype(int)

    X = train_df[FEATURE_COLUMNS]   # Now only the selected features
    y = train_df["target"]

    x_train, x_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    preprocessor = _build_preprocessor()

    logistic_model = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", LogisticRegression(max_iter=2500)),
    ])

    random_forest_model = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", RandomForestClassifier(
            n_estimators=300,
            max_depth=14,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
        )),
    ])

    logistic_model.fit(x_train, y_train)
    random_forest_model.fit(x_train, y_train)

    def score(model: Pipeline) -> dict[str, float]:
        pred = model.predict(x_test)
        prob = model.predict_proba(x_test)[:, 1]
        return {
            "accuracy": float(accuracy_score(y_test, pred)),
            "precision": float(precision_score(y_test, pred, zero_division=0)),
            "recall": float(recall_score(y_test, pred, zero_division=0)),
            "f1": float(f1_score(y_test, pred, zero_division=0)),
            "roc_auc": float(roc_auc_score(y_test, prob)),
        }

    metrics = {
        "Logistic Regression": score(logistic_model),
        "Random Forest": score(random_forest_model),
    }
    best_model_name = max(metrics, key=lambda model_name: metrics[model_name]["f1"])
    best_model = random_forest_model if best_model_name == "Random Forest" else logistic_model

    # Metadata now only includes options for city, restaurant, dish
    metadata: dict[str, Any] = {
        "metrics": metrics,
        "best_model_name": best_model_name,
        "select_options": {
            "city": sorted(df["city"].dropna().astype(str).unique().tolist()),
            "restaurant_name": sorted(df["restaurant_name"].dropna().astype(str).unique().tolist()),
            "dish_name": sorted(df["dish_name"].dropna().astype(str).unique().tolist()),
        },
        "defaults": {
            "quantity": int(df["quantity"].median()),
            "order_month": int(df["order_month"].mode().iloc[0]),
            "order_dayofweek": int(df["order_dayofweek"].mode().iloc[0]),
        },
    }

    joblib.dump(best_model, MODEL_FILE)
    joblib.dump(metadata, META_FILE)

    execute("DELETE FROM training_runs")
    training_row = pd.DataFrame([{
        "best_model_name": best_model_name,
        "logistic_accuracy": metrics["Logistic Regression"]["accuracy"],
        "logistic_precision": metrics["Logistic Regression"]["precision"],
        "logistic_recall": metrics["Logistic Regression"]["recall"],
        "logistic_f1": metrics["Logistic Regression"]["f1"],
        "logistic_roc_auc": metrics["Logistic Regression"]["roc_auc"],
        "rf_accuracy": metrics["Random Forest"]["accuracy"],
        "rf_precision": metrics["Random Forest"]["precision"],
        "rf_recall": metrics["Random Forest"]["recall"],
        "rf_f1": metrics["Random Forest"]["f1"],
        "rf_roc_auc": metrics["Random Forest"]["roc_auc"],
        "trained_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }])
    insert_dataframe("training_runs", training_row)


def bootstrap_model() -> None:
    if not MODEL_FILE.exists() or not META_FILE.exists():
        train_and_save_models()


def load_model():
    bootstrap_model()
    return joblib.load(MODEL_FILE)


def load_metadata() -> dict[str, Any]:
    bootstrap_model()
    return joblib.load(META_FILE)


def predict_delivery(input_data: dict[str, Any]) -> tuple[str, float]:
    model = load_model()
    input_df = pd.DataFrame([input_data])[FEATURE_COLUMNS]
    pred = int(model.predict(input_df)[0])
    prob = float(model.predict_proba(input_df)[0][1])
    return ("Delayed" if pred == 1 else "On-Time", prob)


def get_training_run() -> pd.DataFrame:
    return query_df("SELECT * FROM training_runs ORDER BY id DESC LIMIT 1")