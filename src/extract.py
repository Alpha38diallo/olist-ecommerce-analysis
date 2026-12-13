"""
===========================================================
OLIST E-COMMERCE ANALYTICS
===========================================================

Module: extract.py

Description:
    Extract raw CSV datasets from the Brazilian
    Olist E-Commerce dataset.

    Perform initial data quality checks:
        - File existence
        - Dataset dimensions
        - Missing values
        - Duplicate rows
        - Column information

Author: Alpha Diallo
Project: Olist E-Commerce Analytics
===========================================================
"""

from pathlib import Path
import logging
import sys

import pandas as pd


# =========================================================
# PROJECT CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DATA_DIR = BASE_DIR / "data" / "raw"


# =========================================================
# EXPECTED DATASETS
# =========================================================

DATASETS = {

    "customers": "olist_customers_dataset.csv",

    "geolocation": "olist_geolocation_dataset.csv",

    "order_items": "olist_order_items_dataset.csv",

    "order_payments": "olist_order_payments_dataset.csv",

    "order_reviews": "olist_order_reviews_dataset.csv",

    "orders": "olist_orders_dataset.csv",

    "products": "olist_products_dataset.csv",

    "sellers": "olist_sellers_dataset.csv",

    "product_category_translation":
        "product_category_name_translation.csv"

}


# =========================================================
# LOGGING CONFIGURATION
# =========================================================

logging.basicConfig(

    level=logging.INFO,

    format="%(asctime)s | %(levelname)s | %(message)s",

    datefmt="%Y-%m-%d %H:%M:%S"

)

logger = logging.getLogger(__name__)


# =========================================================
# CHECK DATA DIRECTORY
# =========================================================

def check_data_directory():

    """
    Verify that the raw data directory exists.
    """

    logger.info("Checking raw data directory...")

    if not RAW_DATA_DIR.exists():

        raise FileNotFoundError(
            f"Raw data directory not found: {RAW_DATA_DIR}"
        )

    if not RAW_DATA_DIR.is_dir():

        raise NotADirectoryError(
            f"Invalid data directory: {RAW_DATA_DIR}"
        )

    logger.info("Raw data directory found.")

    logger.info(f"Directory: {RAW_DATA_DIR}")


# =========================================================
# CHECK DATASET FILES
# =========================================================

def check_dataset_files():

    """
    Verify that all expected CSV files exist.
    """

    logger.info("Checking dataset files...")

    missing_files = []

    for dataset_name, filename in DATASETS.items():

        file_path = RAW_DATA_DIR / filename

        if file_path.is_file():

            logger.info(f"FOUND: {filename}")

        else:

            logger.error(f"MISSING: {filename}")

            missing_files.append(filename)

    if missing_files:

        raise FileNotFoundError(

            "Missing dataset files:\n"
            + "\n".join(missing_files)

        )

    logger.info("All dataset files found successfully.")


# =========================================================
# LOAD SINGLE DATASET
# =========================================================

def load_dataset(dataset_name, filename):

    """
    Load one CSV dataset into a Pandas DataFrame.

    Parameters
    ----------
    dataset_name : str
        Logical dataset name.

    filename : str
        CSV filename.

    Returns
    -------
    pandas.DataFrame
    """

    file_path = RAW_DATA_DIR / filename

    logger.info("=" * 60)

    logger.info(f"Loading dataset: {dataset_name}")

    logger.info(f"File: {filename}")

    try:

        dataframe = pd.read_csv(

            file_path,

            encoding="utf-8",

            low_memory=False

        )

        logger.info("Dataset loaded successfully.")

        logger.info(
            f"Rows: {dataframe.shape[0]:,}"
        )

        logger.info(
            f"Columns: {dataframe.shape[1]}"
        )

        return dataframe

    except Exception as error:

        logger.error(
            f"Failed to load {filename}: {error}"
        )

        raise


# =========================================================
# DATA QUALITY CHECK
# =========================================================

def analyze_dataset(dataset_name, dataframe):

    """
    Perform initial data quality checks.
    """

    logger.info("-" * 60)

    logger.info(
        f"Analyzing dataset: {dataset_name}"
    )

    # Dataset dimensions

    rows, columns = dataframe.shape

    logger.info(f"Total rows: {rows:,}")

    logger.info(f"Total columns: {columns}")

    # Missing values

    missing_values = dataframe.isnull().sum()

    total_missing = int(missing_values.sum())

    logger.info(
        f"Total missing values: {total_missing:,}"
    )

    missing_columns = missing_values[
        missing_values > 0
    ]

    if not missing_columns.empty:

        logger.info("Columns containing missing values:")

        for column, count in missing_columns.items():

            logger.info(
                f"  {column}: {count:,}"
            )

    else:

        logger.info("No missing values detected.")

    # Duplicate rows

    duplicate_rows = int(
        dataframe.duplicated().sum()
    )

    logger.info(
        f"Duplicate rows: {duplicate_rows:,}"
    )

    # Column names

    logger.info("Dataset columns:")

    for column in dataframe.columns:

        logger.info(f"  - {column}")

    # Memory usage

    memory_usage = (

        dataframe.memory_usage(
            deep=True
        ).sum() / (1024 ** 2)

    )

    logger.info(
        f"Memory usage: {memory_usage:.2f} MB"
    )

    logger.info("-" * 60)

    return {

        "dataset": dataset_name,

        "rows": rows,

        "columns": columns,

        "missing_values": total_missing,

        "duplicate_rows": duplicate_rows,

        "memory_mb": round(memory_usage, 2)

    }


# =========================================================
# EXTRACT ALL DATASETS
# =========================================================

def extract_data():

    """
    Extract all Olist CSV datasets.

    Returns
    -------
    dict
        Dictionary containing all loaded DataFrames.
    """

    logger.info("=" * 60)

    logger.info("OLIST E-COMMERCE ANALYTICS")

    logger.info("DATA EXTRACTION PIPELINE")

    logger.info("=" * 60)

    check_data_directory()

    check_dataset_files()

    datasets = {}

    quality_reports = []

    for dataset_name, filename in DATASETS.items():

        dataframe = load_dataset(
            dataset_name,
            filename
        )

        datasets[dataset_name] = dataframe

        report = analyze_dataset(
            dataset_name,
            dataframe
        )

        quality_reports.append(report)

    # =====================================================
    # EXTRACTION SUMMARY
    # =====================================================

    logger.info("=" * 60)

    logger.info("EXTRACTION SUMMARY")

    logger.info("=" * 60)

    summary = pd.DataFrame(quality_reports)

    print("\n")

    print(
        summary.to_string(index=False)
    )

    print("\n")

    total_rows = summary["rows"].sum()

    total_missing = summary["missing_values"].sum()

    total_duplicates = summary["duplicate_rows"].sum()

    logger.info(
        f"Datasets extracted: {len(datasets)}"
    )

    logger.info(
        f"Total rows extracted: {total_rows:,}"
    )

    logger.info(
        f"Total missing values: {total_missing:,}"
    )

    logger.info(
        f"Total duplicate rows: {total_duplicates:,}"
    )

    logger.info("=" * 60)

    logger.info(
        "DATA EXTRACTION COMPLETED SUCCESSFULLY!"
    )

    logger.info("=" * 60)

    return datasets


# =========================================================
# MAIN EXECUTION
# =========================================================

def main():

    """
    Main execution function.
    """

    try:

        datasets = extract_data()

        logger.info(
            "All datasets are ready for transformation."
        )

        return datasets

    except Exception as error:

        logger.error(
            f"Extraction pipeline failed: {error}"
        )

        sys.exit(1)


# =========================================================
# SCRIPT ENTRY POINT
# =========================================================

if __name__ == "__main__":
    main()