PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customers (
    customer_id TEXT PRIMARY KEY,
    gender TEXT,
    age_group TEXT,
    city TEXT,
    signup_date TEXT,
    last_order_date TEXT,
    loyalty_points INTEGER,
    churned INTEGER
);

CREATE TABLE IF NOT EXISTS restaurants (
    restaurant_name TEXT PRIMARY KEY,
    city TEXT
);

CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT,
    order_date TEXT,
    restaurant_name TEXT,
    dish_name TEXT,
    category TEXT,
    quantity INTEGER,
    price REAL,
    payment_method TEXT,
    order_frequency INTEGER,
    rating INTEGER,
    rating_date TEXT,
    delivery_status TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (restaurant_name) REFERENCES restaurants(restaurant_name)
);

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
);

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
);
