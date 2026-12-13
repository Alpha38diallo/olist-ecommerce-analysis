"""
Olist E-Commerce Analytics
Centralized project configuration.
"""

import os
from pathlib import Path

from dotenv import load_dotenv


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

RAW_DATA_DIR = DATA_DIR / "raw"

PROCESSED_DATA_DIR = DATA_DIR / "processed"

ANALYSIS_DIR = PROCESSED_DATA_DIR / "analysis"

DASHBOARD_DIR = BASE_DIR / "dashboard"

SQL_DIR = BASE_DIR / "sql"


# ==========================================
# ENVIRONMENT VARIABLES
# ==========================================

load_dotenv(BASE_DIR / ".env")


# ==========================================
# POSTGRESQL CONFIGURATION
# ==========================================

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "olist_ecommerce"),
    "user": os.getenv("DB_USER", os.getenv("USER")),
}

if os.getenv("DB_PASSWORD"):
    DB_CONFIG["password"] = os.getenv("DB_PASSWORD")


# ==========================================
# DATASET FILES
# ==========================================

DATASET_FILES = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}


# ==========================================
# CREATE OUTPUT DIRECTORIES
# ==========================================

def create_directories():
    """Create required output directories."""

    directories = [
        RAW_DATA_DIR,
        PROCESSED_DATA_DIR,
        ANALYSIS_DIR,
        DASHBOARD_DIR,
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":

    create_directories()

    print("Olist E-Commerce Analytics")
    print("Configuration loaded successfully!")
    print(f"Project directory: {BASE_DIR}")
    print(f"Database: {DB_CONFIG['dbname']}")
    print(f"Dataset files configured: {len(DATASET_FILES)}")
