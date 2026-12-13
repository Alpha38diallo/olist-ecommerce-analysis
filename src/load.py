"""
============================================================
OLIST E-COMMERCE ANALYTICS
============================================================

Module: load.py

Description:
    Load the 9 cleaned Olist datasets into PostgreSQL.

Features:
    - PostgreSQL connection
    - CSV validation
    - Fast COPY loading
    - Foreign key dependency management
    - Transaction management
    - Duplicate loading prevention
    - Row count verification
    - Detailed logging

Author: Alpha Diallo
Project: Olist E-Commerce Analytics
============================================================
"""

import argparse
import csv
import logging
import os
import sys
import time

from pathlib import Path

import psycopg2
from psycopg2 import sql


# ==========================================================
# PROJECT CONFIGURATION
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "data" / "processed"

DATABASE_CONFIG = {
    "dbname": os.getenv("PGDATABASE", "olist_ecommerce"),
    "user": os.getenv("PGUSER", os.getenv("USER")),
    "host": os.getenv("PGHOST", ""),
    "port": os.getenv("PGPORT", "5432"),
}


# ==========================================================
# DATASET CONFIGURATION
# ==========================================================

# IMPORTANT:
# The order below respects PostgreSQL foreign keys.
#
# Parent tables must be loaded before child tables.

DATASETS = {
    "customers": "clean_customers.csv",

    "sellers": "clean_sellers.csv",

    "product_category_translation":
        "clean_product_category_translation.csv",

    "products": "clean_products.csv",

    "geolocation": "clean_geolocation.csv",

    "orders": "clean_orders.csv",

    "order_items": "clean_order_items.csv",

    "order_payments": "clean_order_payments.csv",

    "order_reviews": "clean_order_reviews.csv",
}


# ==========================================================
# AUTO-GENERATED DATABASE COLUMNS
# ==========================================================

# These columns exist in PostgreSQL but not in the CSV.
# PostgreSQL generates their values automatically.

GENERATED_COLUMNS = {
    "geolocation": {"geolocation_id"},
    "order_reviews": {"review_row_id"},
}


# ==========================================================
# LOGGING CONFIGURATION
# ==========================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


# ==========================================================
# DATABASE CONNECTION
# ==========================================================

def connect_database():

    """
    Establish a connection to PostgreSQL.
    """

    logger.info("=" * 60)
    logger.info("CONNECTING TO POSTGRESQL")
    logger.info("=" * 60)

    try:

        connection = psycopg2.connect(
            **DATABASE_CONFIG
        )

        connection.autocommit = False

        logger.info(
            "PostgreSQL connection established successfully."
        )

        logger.info(
            f"Database: {DATABASE_CONFIG['dbname']}"
        )

        return connection

    except psycopg2.Error as error:

        logger.error(
            f"PostgreSQL connection failed: {error}"
        )

        raise


# ==========================================================
# CHECK PROCESSED DIRECTORY
# ==========================================================

def check_processed_directory():

    """
    Verify that the processed data directory exists.
    """

    logger.info("Checking processed data directory...")

    if not PROCESSED_DIR.is_dir():

        raise FileNotFoundError(
            f"Processed directory not found: {PROCESSED_DIR}"
        )

    logger.info(
        f"Processed directory found: {PROCESSED_DIR}"
    )


# ==========================================================
# CHECK CSV FILES
# ==========================================================

def check_csv_files():

    """
    Verify that all 9 cleaned CSV files exist.
    """

    logger.info("=" * 60)
    logger.info("CHECKING CLEANED DATASETS")
    logger.info("=" * 60)

    missing_files = []

    for table_name, filename in DATASETS.items():

        file_path = PROCESSED_DIR / filename

        if file_path.is_file():

            logger.info(
                f"FOUND: {filename}"
            )

        else:

            logger.error(
                f"MISSING: {filename}"
            )

            missing_files.append(filename)

    if missing_files:

        raise FileNotFoundError(
            "Missing cleaned datasets:\n"
            + "\n".join(missing_files)
        )

    logger.info(
        "All 9 cleaned datasets found successfully."
    )


# ==========================================================
# GET DATABASE TABLE COLUMNS
# ==========================================================

def get_table_columns(cursor, table_name):

    """
    Retrieve the columns of a PostgreSQL table
    in their original order.
    """

    cursor.execute(
        """
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = %s
        ORDER BY ordinal_position
        """,
        (table_name,),
    )

    columns = [
        row[0]
        for row in cursor.fetchall()
    ]

    if not columns:

        raise ValueError(
            f"Table not found in PostgreSQL: {table_name}"
        )

    return columns


# ==========================================================
# READ CSV HEADER
# ==========================================================

def get_csv_columns(file_path):

    """
    Read CSV column names without loading the
    entire dataset into memory.
    """

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as csv_file:

        reader = csv.reader(csv_file)

        try:

            columns = next(reader)

        except StopIteration:

            raise ValueError(
                f"Empty CSV file: {file_path}"
            )

    if not columns:

        raise ValueError(
            f"CSV header is empty: {file_path}"
        )

    if len(columns) != len(set(columns)):

        raise ValueError(
            f"Duplicate CSV column names: {file_path}"
        )

    return columns


# ==========================================================
# VALIDATE CSV STRUCTURE
# ==========================================================

def validate_csv_structure(
    cursor,
    table_name,
    file_path,
):

    """
    Compare CSV columns with PostgreSQL columns.

    Automatically generated columns are excluded
    from the CSV requirements.
    """

    csv_columns = get_csv_columns(file_path)

    database_columns = get_table_columns(
        cursor,
        table_name,
    )

    generated = GENERATED_COLUMNS.get(
        table_name,
        set(),
    )

    expected_columns = [
        column
        for column in database_columns
        if column not in generated
    ]

    if set(csv_columns) != set(expected_columns):

        missing = sorted(
            set(expected_columns) - set(csv_columns)
        )

        unexpected = sorted(
            set(csv_columns) - set(expected_columns)
        )

        raise ValueError(
            f"Column mismatch for {table_name}. "
            f"Missing: {missing}. "
            f"Unexpected: {unexpected}"
        )

    logger.info(
        f"CSV structure validated: {table_name}"
    )

    return csv_columns


# ==========================================================
# COUNT CSV RECORDS
# ==========================================================

def count_csv_records(file_path):

    """
    Count actual CSV records, not physical lines.

    This correctly handles multiline review comments.
    """

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as csv_file:

        reader = csv.reader(csv_file)

        header = next(reader, None)

        if header is None:

            raise ValueError(
                f"Empty CSV file: {file_path}"
            )

        expected_width = len(header)

        total_rows = 0

        for row in reader:

            if len(row) != expected_width:

                raise ValueError(
                    f"Invalid CSV record in {file_path.name}: "
                    f"record {total_rows + 1} has "
                    f"{len(row)} columns; "
                    f"expected {expected_width}"
                )

            total_rows += 1

    return total_rows


# ==========================================================
# COUNT DATABASE ROWS
# ==========================================================

def count_table_rows(cursor, table_name):

    """
    Count rows currently stored in PostgreSQL.
    """

    query = sql.SQL(
        "SELECT COUNT(*) FROM {}"
    ).format(
        sql.Identifier(table_name)
    )

    cursor.execute(query)

    return cursor.fetchone()[0]


# ==========================================================
# CHECK EXISTING DATA
# ==========================================================

def check_existing_data(cursor):

    """
    Prevent accidental duplicate loading.

    If any target table contains data, stop
    unless explicit replacement was requested.
    """

    existing_tables = []

    for table_name in DATASETS:

        count = count_table_rows(
            cursor,
            table_name,
        )

        if count > 0:

            existing_tables.append(
                (table_name, count)
            )

    return existing_tables


# ==========================================================
# CLEAR TABLES FOR EXPLICIT RELOAD
# ==========================================================

def clear_tables(cursor):

    """
    Clear all target tables in one transaction.

    Only called when --replace is explicitly used.

    RESTART IDENTITY resets generated IDs.

    No CASCADE is used to avoid affecting
    unrelated tables.
    """

    logger.warning(
        "Replacement requested: clearing target tables."
    )

    table_identifiers = [
        sql.Identifier(table_name)
        for table_name in DATASETS
    ]

    query = sql.SQL(
        "TRUNCATE TABLE {} RESTART IDENTITY"
    ).format(
        sql.SQL(", ").join(table_identifiers)
    )

    cursor.execute(query)

    logger.info(
        "Target tables cleared successfully."
    )


# ==========================================================
# LOAD SINGLE DATASET
# ==========================================================

def load_dataset(
    cursor,
    table_name,
    filename,
):

    """
    Load one CSV file using PostgreSQL COPY.

    COPY supports quoted fields and multiline text.

    Generated identity columns are excluded because
    the COPY statement specifies only CSV columns.
    """

    file_path = PROCESSED_DIR / filename

    logger.info("=" * 60)

    logger.info(
        f"LOADING TABLE: {table_name}"
    )

    logger.info(
        f"File: {filename}"
    )

    start_time = time.perf_counter()

    # Validate CSV columns.

    csv_columns = validate_csv_structure(
        cursor,
        table_name,
        file_path,
    )

    # Count CSV records.

    expected_rows = count_csv_records(
        file_path
    )

    logger.info(
        f"Expected rows: {expected_rows:,}"
    )

    # Construct safe SQL identifiers.

    columns_sql = sql.SQL(", ").join(
        sql.Identifier(column)
        for column in csv_columns
    )

    copy_query = sql.SQL(
        """
        COPY {} ({})
        FROM STDIN
        WITH (
            FORMAT CSV,
            HEADER TRUE,
            DELIMITER ',',
            QUOTE '"',
            ESCAPE '"',
            NULL ''
        )
        """
    ).format(
        sql.Identifier(table_name),
        columns_sql,
    )

    # Execute PostgreSQL COPY.

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as csv_file:

        cursor.copy_expert(
            copy_query.as_string(cursor),
            csv_file,
        )

    # Verify the database row count.

    loaded_rows = count_table_rows(
        cursor,
        table_name,
    )

    if loaded_rows != expected_rows:

        raise ValueError(
            f"Row count mismatch for {table_name}: "
            f"expected {expected_rows:,}, "
            f"found {loaded_rows:,}"
        )

    elapsed = time.perf_counter() - start_time

    logger.info(
        f"Rows loaded: {loaded_rows:,}"
    )

    logger.info(
        f"Loading time: {elapsed:.2f} seconds"
    )

    logger.info(
        f"Table loaded successfully: {table_name}"
    )

    return {
        "table": table_name,
        "expected_rows": expected_rows,
        "loaded_rows": loaded_rows,
        "status": "SUCCESS",
        "duration_seconds": round(elapsed, 2),
    }


# ==========================================================
# LOAD ALL DATASETS
# ==========================================================

def load_data(replace=False):

    """
    Execute the complete PostgreSQL loading pipeline.

    All operations use a single transaction.

    If one table fails, the entire transaction
    is rolled back.
    """

    logger.info("=" * 60)

    logger.info("OLIST E-COMMERCE ANALYTICS")

    logger.info("POSTGRESQL DATA LOADING PIPELINE")

    logger.info("=" * 60)

    pipeline_start = time.perf_counter()

    check_processed_directory()

    check_csv_files()

    connection = None

    reports = []

    try:

        connection = connect_database()

        with connection.cursor() as cursor:

            # Check existing database records.

            existing_tables = check_existing_data(
                cursor
            )

            if existing_tables:

                logger.warning(
                    "Existing data detected:"
                )

                for table_name, count in existing_tables:

                    logger.warning(
                        f"{table_name}: {count:,} rows"
                    )

                if not replace:

                    raise RuntimeError(
                        "Loading stopped because target "
                        "tables already contain data. "
                        "Use --replace only if you want "
                        "to reload all 9 tables."
                    )

            # Explicit replacement only.

            if replace:

                clear_tables(cursor)

            # Load datasets in dependency order.

            for table_name, filename in DATASETS.items():

                report = load_dataset(
                    cursor,
                    table_name,
                    filename,
                )

                reports.append(report)

        # Commit only after every table succeeds.

        connection.commit()

        logger.info(
            "PostgreSQL transaction committed successfully."
        )

    except Exception:

        if connection is not None:

            connection.rollback()

            logger.error(
                "Transaction rolled back. "
                "No partial loading was committed."
            )

        raise

    finally:

        if connection is not None:

            connection.close()

            logger.info(
                "PostgreSQL connection closed."
            )

    # ======================================================
    # FINAL REPORT
    # ======================================================

    total_expected = sum(
        report["expected_rows"]
        for report in reports
    )

    total_loaded = sum(
        report["loaded_rows"]
        for report in reports
    )

    total_time = (
        time.perf_counter() - pipeline_start
    )

    logger.info("=" * 60)

    logger.info("FINAL LOADING REPORT")

    logger.info("=" * 60)

    print()

    print(
        f"{'TABLE':<32}"
        f"{'ROWS':>12}"
        f"{'STATUS':>12}"
    )

    print("-" * 56)

    for report in reports:

        print(
            f"{report['table']:<32}"
            f"{report['loaded_rows']:>12,}"
            f"{report['status']:>12}"
        )

    print("-" * 56)

    print(
        f"{'TOTAL':<32}"
        f"{total_loaded:>12,}"
        f"{'SUCCESS':>12}"
    )

    print()

    logger.info(
        f"Tables loaded: {len(reports)}"
    )

    logger.info(
        f"Expected records: {total_expected:,}"
    )

    logger.info(
        f"Loaded records: {total_loaded:,}"
    )

    logger.info(
        f"Total execution time: {total_time:.2f} seconds"
    )

    logger.info("=" * 60)

    logger.info(
        "DATA LOADING COMPLETED SUCCESSFULLY!"
    )

    logger.info("=" * 60)

    return reports


# ==========================================================
# COMMAND LINE ARGUMENTS
# ==========================================================

def parse_arguments():

    parser = argparse.ArgumentParser(
        description=(
            "Load cleaned Olist datasets into PostgreSQL."
        )
    )

    parser.add_argument(
        "--replace",
        action="store_true",
        help=(
            "Explicitly replace existing data "
            "in all 9 target tables."
        ),
    )

    return parser.parse_args()


# ==========================================================
# MAIN EXECUTION
# ==========================================================

def main():

    args = parse_arguments()

    try:

        load_data(
            replace=args.replace
        )

    except Exception:

        logger.exception(
            "PostgreSQL loading pipeline failed."
        )

        sys.exit(1)


# ==========================================================
# SCRIPT ENTRY POINT
# ==========================================================

if __name__ == "__main__":
    main()