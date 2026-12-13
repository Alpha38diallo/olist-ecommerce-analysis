"""
============================================================
OLIST E-COMMERCE ANALYTICS
============================================================

Module: transform.py

Description:
    Clean and transform the 9 Olist datasets.

Author: Alpha Diallo
Project: Olist E-Commerce Analytics
============================================================
"""

from pathlib import Path
import logging
import sys
import pandas as pd


# ==========================================================
# CONFIGURATION
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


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
        "product_category_name_translation.csv",
}


# ==========================================================
# LOGGING
# ==========================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(__name__)


# ==========================================================
# DATE COLUMNS
# ==========================================================

DATE_COLUMNS = {
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "order_items": [
        "shipping_limit_date",
    ],
    "order_reviews": [
        "review_creation_date",
        "review_answer_timestamp",
    ],
}


# ==========================================================
# NUMERIC COLUMNS
# ==========================================================

NUMERIC_COLUMNS = {
    "geolocation": [
        "geolocation_lat",
        "geolocation_lng",
    ],
    "order_items": [
        "price",
        "freight_value",
    ],
    "order_payments": [
        "payment_sequential",
        "payment_installments",
        "payment_value",
    ],
    "order_reviews": [
        "review_score",
    ],
    "products": [
        "product_name_length",
        "product_description_length",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ],
}


# ==========================================================
# REQUIRED IDENTIFIERS
# ==========================================================

REQUIRED_KEYS = {
    "customers": ["customer_id"],
    "geolocation": ["geolocation_zip_code_prefix"],
    "order_items": [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
    ],
    "order_payments": ["order_id"],
    "order_reviews": ["review_id", "order_id"],
    "orders": ["order_id", "customer_id"],
    "products": ["product_id"],
    "sellers": ["seller_id"],
    "product_category_translation": [
        "product_category_name",
    ],
}


# ==========================================================
# LOAD RAW DATA
# ==========================================================

def load_raw_data(dataset_name, filename):

    file_path = RAW_DIR / filename

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    logger.info(f"Loading: {filename}")

    dataframe = pd.read_csv(
        file_path,
        encoding="utf-8",
        low_memory=False
    )

    logger.info(
        f"Loaded {len(dataframe):,} rows"
    )

    return dataframe


# ==========================================================
# CLEAN COLUMN NAMES
# ==========================================================

def clean_column_names(dataframe):

    dataframe.columns = (
        dataframe.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    corrections = {
        "product_name_lenght": "product_name_length",
        "product_description_lenght":
            "product_description_length",
    }

    dataframe.rename(
        columns=corrections,
        inplace=True
    )

    return dataframe


# ==========================================================
# CLEAN TEXT COLUMNS
# ==========================================================

def clean_text_columns(dataframe):

    text_columns = dataframe.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in text_columns:

        # Strip whitespace without converting nulls
        # or identifiers into string representations.
        dataframe[column] = dataframe[column].map(
            lambda value: value.strip()
            if isinstance(value, str)
            else value
        )

        # Replace empty strings with missing values.
        dataframe[column] = dataframe[column].replace(
            "",
            pd.NA
        )

    return dataframe


# ==========================================================
# REMOVE DUPLICATES
# ==========================================================

def remove_duplicates(dataframe):

    before = len(dataframe)

    dataframe = dataframe.drop_duplicates().copy()

    removed = before - len(dataframe)

    logger.info(
        f"Exact duplicate rows removed: {removed:,}"
    )

    return dataframe, removed


# ==========================================================
# CONVERT DATE COLUMNS
# ==========================================================

def convert_dates(dataset_name, dataframe):

    columns = DATE_COLUMNS.get(dataset_name, [])

    for column in columns:

        if column in dataframe.columns:

            original = dataframe[column].copy()

            dataframe[column] = pd.to_datetime(
                dataframe[column],
                errors="coerce"
            )

            invalid = (
                original.notna()
                & dataframe[column].isna()
            ).sum()

            if invalid > 0:
                logger.warning(
                    f"{column}: {invalid:,} invalid dates"
                )

    return dataframe


# ==========================================================
# CONVERT NUMERIC COLUMNS
# ==========================================================

def convert_numeric(dataset_name, dataframe):

    columns = NUMERIC_COLUMNS.get(dataset_name, [])

    integer_columns = {
        "product_name_length",
        "product_description_length",
        "product_photos_qty",
        "payment_sequential",
        "payment_installments",
        "review_score",
    }

    for column in columns:

        if column not in dataframe.columns:
            continue

        original = dataframe[column].copy()

        dataframe[column] = pd.to_numeric(
            dataframe[column],
            errors="coerce"
        )

        invalid = (
            original.notna()
            & dataframe[column].isna()
        ).sum()

        if invalid > 0:
            logger.warning(
                f"{column}: {invalid:,} invalid numbers"
            )

        if column in integer_columns:

            values = dataframe[column].dropna()

            if not (values % 1 == 0).all():
                raise ValueError(
                    f"{column} contains non-integer values"
                )

            dataframe[column] = (
                dataframe[column].astype("Int64")
            )

    return dataframe

# ==========================================================
# HANDLE MISSING VALUES
# ==========================================================

def handle_missing_values(dataset_name, dataframe):

    """
    Preserve legitimate missing values.

    Missing review comments, delivery dates and
    product attributes should not automatically
    cause row deletion.
    """

    if dataset_name == "products":

        if "product_category_name" in dataframe.columns:

            dataframe["product_category_name"] = (
                dataframe["product_category_name"]
                .fillna("unknown")
            )

    if dataset_name == "order_reviews":

        for column in [
            "review_comment_title",
            "review_comment_message",
        ]:

            if column in dataframe.columns:

                dataframe[column] = (
                    dataframe[column]
                    .fillna("")
                )

    return dataframe


# ==========================================================
# VALIDATE REQUIRED KEYS
# ==========================================================

def validate_required_keys(dataset_name, dataframe):

    keys = REQUIRED_KEYS.get(dataset_name, [])

    missing_columns = [
        column for column in keys
        if column not in dataframe.columns
    ]

    if missing_columns:
        raise ValueError(
            f"{dataset_name}: missing key columns: "
            f"{missing_columns}"
        )

    missing_keys = dataframe[keys].isna().any(axis=1)

    invalid_rows = int(missing_keys.sum())

    if invalid_rows > 0:

        logger.warning(
            f"{dataset_name}: {invalid_rows:,} rows "
            "contain missing required identifiers."
        )

        # Keep the rows for auditing rather than
        # silently deleting business records.

    return dataframe


# ==========================================================
# VALIDATE BUSINESS VALUES
# ==========================================================

def validate_business_values(dataset_name, dataframe):

    """
    Report suspicious values without silently
    removing legitimate business records.
    """

    non_negative_columns = {
        "order_items": [
            "price",
            "freight_value",
        ],
        "order_payments": [
            "payment_value",
        ],
        "products": [
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm",
        ],
    }

    for column in non_negative_columns.get(
        dataset_name, []
    ):

        if column in dataframe.columns:

            invalid_count = int(
                (dataframe[column] < 0).sum()
            )

            if invalid_count > 0:
                logger.warning(
                    f"{dataset_name}.{column}: "
                    f"{invalid_count:,} negative values"
                )

    if dataset_name == "order_reviews":

        if "review_score" in dataframe.columns:

            invalid_scores = int(
                (
                    dataframe["review_score"].notna()
                    & ~dataframe["review_score"].between(
                        1, 5
                    )
                ).sum()
            )

            if invalid_scores > 0:
                logger.warning(
                    f"Invalid review scores: "
                    f"{invalid_scores:,}"
                )

    return dataframe


# ==========================================================
# TRANSFORM SINGLE DATASET
# ==========================================================

def transform_dataset(dataset_name, dataframe):

    logger.info("=" * 60)

    logger.info(
        f"Transforming dataset: {dataset_name}"
    )

    original_rows = len(dataframe)

    original_missing = int(
        dataframe.isna().sum().sum()
    )

    dataframe = dataframe.copy()

    dataframe = clean_column_names(dataframe)

    dataframe = clean_text_columns(dataframe)

    dataframe, removed_duplicates = (
        remove_duplicates(dataframe)
    )

    dataframe = convert_dates(
        dataset_name,
        dataframe
    )

    dataframe = convert_numeric(
        dataset_name,
        dataframe
    )

    dataframe = handle_missing_values(
        dataset_name,
        dataframe
    )

    dataframe = validate_required_keys(
        dataset_name,
        dataframe
    )

    dataframe = validate_business_values(
        dataset_name,
        dataframe
    )

    final_rows = len(dataframe)

    final_missing = int(
        dataframe.isna().sum().sum()
    )

    report = {
        "dataset": dataset_name,
        "raw_rows": original_rows,
        "clean_rows": final_rows,
        "removed_duplicates": removed_duplicates,
        "raw_missing": original_missing,
        "clean_missing": final_missing,
    }

    logger.info(
        f"Original rows: {original_rows:,}"
    )

    logger.info(
        f"Clean rows: {final_rows:,}"
    )

    logger.info(
        f"Missing values remaining: {final_missing:,}"
    )

    logger.info(
        f"Transformation completed: {dataset_name}"
    )

    return dataframe, report


# ==========================================================
# SAVE PROCESSED DATA
# ==========================================================

def save_processed_data(dataset_name, dataframe):

    filename = f"clean_{dataset_name}.csv"

    output_path = PROCESSED_DIR / filename

    dataframe.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
        date_format="%Y-%m-%d %H:%M:%S"
    )

    logger.info(
        f"Saved: {output_path}"
    )


# ==========================================================
# TRANSFORM ALL DATASETS
# ==========================================================

def transform_data():

    logger.info("=" * 60)

    logger.info("OLIST E-COMMERCE ANALYTICS")

    logger.info("DATA TRANSFORMATION PIPELINE")

    logger.info("=" * 60)

    if not RAW_DIR.is_dir():
        raise FileNotFoundError(
            f"Raw data directory not found: {RAW_DIR}"
        )

    reports = []

    for dataset_name, filename in DATASETS.items():

        dataframe = load_raw_data(
            dataset_name,
            filename
        )

        clean_dataframe, report = transform_dataset(
            dataset_name,
            dataframe
        )

        save_processed_data(
            dataset_name,
            clean_dataframe
        )

        reports.append(report)

        # Release memory between large datasets.
        del dataframe
        del clean_dataframe

    summary = pd.DataFrame(reports)

    logger.info("=" * 60)

    logger.info("TRANSFORMATION SUMMARY")

    logger.info("=" * 60)

    print()
    print(
        summary.to_string(index=False)
    )
    print()

    logger.info(
        f"Datasets transformed: {len(summary)}"
    )

    logger.info(
        f"Original rows: "
        f"{summary['raw_rows'].sum():,}"
    )

    logger.info(
        f"Processed rows: "
        f"{summary['clean_rows'].sum():,}"
    )

    logger.info(
        f"Duplicates removed: "
        f"{summary['removed_duplicates'].sum():,}"
    )

    logger.info(
        f"Missing values remaining: "
        f"{summary['clean_missing'].sum():,}"
    )

    report_path = (
        PROCESSED_DIR / "transformation_report.csv"
    )

    summary.to_csv(
        report_path,
        index=False
    )

    logger.info(
        f"Transformation report saved: {report_path}"
    )

    logger.info("=" * 60)

    logger.info(
        "DATA TRANSFORMATION COMPLETED SUCCESSFULLY!"
    )

    logger.info("=" * 60)

    return summary


# ==========================================================
# MAIN EXECUTION
# ==========================================================

def main():

    try:

        transform_data()

    except Exception:

        logger.exception(
            "Transformation pipeline failed"
        )

        sys.exit(1)


# ==========================================================
# SCRIPT ENTRY POINT
# ==========================================================

if __name__ == "__main__":
    main()