"""
============================================================
OLIST E-COMMERCE ANALYTICS
============================================================

Module: analysis.py

Description:
    Perform business analytics using PostgreSQL
    and Pandas.

    Generate analytical datasets for visualization.

Features:
    - PostgreSQL connection
    - Business KPI calculations
    - Revenue analysis
    - Monthly sales trends
    - Product category performance
    - Seller performance
    - Customer retention
    - Payment analysis
    - Customer satisfaction
    - Delivery performance
    - Geographic analysis
    - CSV exports

Author: Alpha Diallo
Project: Olist E-Commerce Analytics
============================================================
"""

import logging
import os
import sys
import time

from pathlib import Path

import pandas as pd
import psycopg2


# ==========================================================
# PROJECT CONFIGURATION
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

ANALYSIS_DIR = (
    BASE_DIR / "data" / "processed" / "analysis"
)

ANALYSIS_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==========================================================
# DATABASE CONFIGURATION
# ==========================================================

DATABASE_CONFIG = {
    "dbname": os.getenv(
        "PGDATABASE",
        "olist_ecommerce"
    ),
    "user": os.getenv(
        "PGUSER",
        os.getenv("USER")
    ),
    "host": os.getenv(
        "PGHOST",
        ""
    ),
    "port": os.getenv(
        "PGPORT",
        "5432"
    ),
}


# ==========================================================
# LOGGING CONFIGURATION
# ==========================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(__name__)


# ==========================================================
# SQL ANALYTICAL QUERIES
# ==========================================================

QUERIES = {

    # ------------------------------------------------------
    # 01. REVENUE OVERVIEW
    # ------------------------------------------------------

    "revenue_overview": """

        SELECT

            COUNT(DISTINCT oi.order_id)
                AS delivered_orders,

            COUNT(*)
                AS items_sold,

            ROUND(
                SUM(oi.price),
                2
            ) AS merchandise_revenue_brl,

            ROUND(
                SUM(oi.freight_value),
                2
            ) AS freight_brl

        FROM order_items oi

        JOIN orders o
            ON oi.order_id = o.order_id

        WHERE o.order_status = 'delivered';

    """,


    # ------------------------------------------------------
    # 02. MONTHLY REVENUE
    # ------------------------------------------------------

    "monthly_revenue": """

        SELECT

            TO_CHAR(
                DATE_TRUNC(
                    'month',
                    o.order_purchase_timestamp
                ),
                'YYYY-MM'
            ) AS month,

            COUNT(DISTINCT o.order_id)
                AS delivered_orders,

            ROUND(
                SUM(oi.price),
                2
            ) AS merchandise_revenue_brl

        FROM orders o

        JOIN order_items oi
            ON o.order_id = oi.order_id

        WHERE
            o.order_status = 'delivered'

            AND o.order_purchase_timestamp
                IS NOT NULL

        GROUP BY
            DATE_TRUNC(
                'month',
                o.order_purchase_timestamp
            )

        ORDER BY
            DATE_TRUNC(
                'month',
                o.order_purchase_timestamp
            );

    """,


    # ------------------------------------------------------
    # 03. MONTHLY ORDERS
    # ------------------------------------------------------

    "monthly_orders": """

        SELECT

            TO_CHAR(
                DATE_TRUNC(
                    'month',
                    order_purchase_timestamp
                ),
                'YYYY-MM'
            ) AS month,

            COUNT(*)
                AS total_orders,

            COUNT(*) FILTER (
                WHERE order_status = 'delivered'
            ) AS delivered,

            COUNT(*) FILTER (
                WHERE order_status = 'canceled'
            ) AS canceled,

            COUNT(*) FILTER (
                WHERE order_status NOT IN (
                    'delivered',
                    'canceled'
                )
                OR order_status IS NULL
            ) AS other_status

        FROM orders

        WHERE order_purchase_timestamp
            IS NOT NULL

        GROUP BY
            DATE_TRUNC(
                'month',
                order_purchase_timestamp
            )

        ORDER BY
            DATE_TRUNC(
                'month',
                order_purchase_timestamp
            );

    """,


    # ------------------------------------------------------
    # 04. TOP PRODUCT CATEGORIES
    # ------------------------------------------------------

    "top_categories": """

        SELECT

            COALESCE(
                t.product_category_name_english,
                p.product_category_name,
                'unknown'
            ) AS category,

            COUNT(*)
                AS items_sold,

            ROUND(
                SUM(oi.price),
                2
            ) AS merchandise_revenue_brl

        FROM order_items oi

        JOIN orders o
            ON oi.order_id = o.order_id

        JOIN products p
            ON oi.product_id = p.product_id

        LEFT JOIN product_category_translation t
            ON p.product_category_name =
               t.product_category_name

        WHERE o.order_status = 'delivered'

        GROUP BY 1

        ORDER BY
            merchandise_revenue_brl DESC,
            category

        LIMIT 10;

    """,


    # ------------------------------------------------------
    # 05. TOP SELLERS
    # ------------------------------------------------------

    "top_sellers": """

        SELECT

            oi.seller_id,

            s.seller_state,

            COUNT(DISTINCT oi.order_id)
                AS orders_served,

            COUNT(*)
                AS items_sold,

            ROUND(
                SUM(oi.price),
                2
            ) AS merchandise_revenue_brl

        FROM order_items oi

        JOIN orders o
            ON oi.order_id = o.order_id

        JOIN sellers s
            ON oi.seller_id = s.seller_id

        WHERE o.order_status = 'delivered'

        GROUP BY
            oi.seller_id,
            s.seller_state

        ORDER BY
            merchandise_revenue_brl DESC,
            oi.seller_id

        LIMIT 10;

    """,


    # ------------------------------------------------------
    # 06. UNIQUE CUSTOMERS
    # ------------------------------------------------------

    "unique_customers": """

        SELECT

            COUNT(
                DISTINCT c.customer_unique_id
            ) AS unique_buyers_all_orders,

            COUNT(
                DISTINCT c.customer_unique_id
            ) FILTER (
                WHERE o.order_status = 'delivered'
            ) AS unique_buyers_delivered

        FROM orders o

        JOIN customers c
            ON o.customer_id = c.customer_id;

    """,


    # ------------------------------------------------------
    # 07. CUSTOMER RETENTION
    # ------------------------------------------------------

    "customer_retention": """

        WITH buyer_orders AS (

            SELECT

                c.customer_unique_id,

                COUNT(DISTINCT o.order_id)
                    AS order_count

            FROM orders o

            JOIN customers c
                ON o.customer_id = c.customer_id

            GROUP BY
                c.customer_unique_id

        )

        SELECT

            COUNT(*)
                AS unique_buyers,

            COUNT(*) FILTER (
                WHERE order_count >= 2
            ) AS repeat_buyers,

            ROUND(

                100.0 * COUNT(*) FILTER (
                    WHERE order_count >= 2
                )

                / NULLIF(COUNT(*), 0),

                2

            ) AS repeat_buyer_rate_pct

        FROM buyer_orders;

    """,


    # ------------------------------------------------------
    # 08. PAYMENT METHODS
    # ------------------------------------------------------

    "payment_methods": """

        SELECT

            COALESCE(
                payment_type,
                'unknown'
            ) AS payment_type,

            COUNT(*)
                AS payment_records,

            COUNT(DISTINCT order_id)
                AS orders_using_method,

            ROUND(
                SUM(payment_value),
                2
            ) AS payment_value_brl,

            ROUND(

                100.0 * SUM(payment_value)

                / NULLIF(
                    SUM(SUM(payment_value)) OVER (),
                    0
                ),

                2

            ) AS value_share_pct

        FROM order_payments

        GROUP BY payment_type

        ORDER BY
            payment_value_brl DESC NULLS LAST;

    """,


    # ------------------------------------------------------
    # 09. CUSTOMER SATISFACTION
    # ------------------------------------------------------

    "customer_satisfaction": """

        SELECT

            review_score,

            COUNT(*)
                AS review_count,

            ROUND(

                100.0 * COUNT(*)

                / NULLIF(
                    SUM(COUNT(*)) OVER (),
                    0
                ),

                2

            ) AS review_share_pct

        FROM order_reviews

        GROUP BY review_score

        ORDER BY review_score;

    """,


    # ------------------------------------------------------
    # 10. DELIVERY PERFORMANCE
    # ------------------------------------------------------

    "delivery_performance": """

        SELECT

            COUNT(*)
                AS deliveries_with_dates,

            ROUND(

                AVG(

                    EXTRACT(
                        EPOCH FROM (
                            order_delivered_customer_date
                            - order_purchase_timestamp
                        )
                    ) / 86400.0

                )::numeric,

                2

            ) AS avg_delivery_days,

            ROUND(

                100.0 * COUNT(*) FILTER (

                    WHERE
                        order_delivered_customer_date::date
                        >
                        order_estimated_delivery_date::date

                )

                / NULLIF(COUNT(*), 0),

                2

            ) AS late_delivery_rate_pct

        FROM orders

        WHERE
            order_status = 'delivered'

            AND order_purchase_timestamp
                IS NOT NULL

            AND order_delivered_customer_date
                IS NOT NULL

            AND order_estimated_delivery_date
                IS NOT NULL

            AND order_delivered_customer_date
                >= order_purchase_timestamp;

    """,


    # ------------------------------------------------------
    # 11. GEOGRAPHIC REVENUE
    # ------------------------------------------------------

    "geographic_revenue": """

        SELECT

            c.customer_state,

            COUNT(DISTINCT o.order_id)
                AS delivered_orders,

            ROUND(
                SUM(oi.price),
                2
            ) AS merchandise_revenue_brl

        FROM orders o

        JOIN customers c
            ON o.customer_id = c.customer_id

        JOIN order_items oi
            ON o.order_id = oi.order_id

        WHERE o.order_status = 'delivered'

        GROUP BY
            c.customer_state

        ORDER BY
            merchandise_revenue_brl DESC,
            c.customer_state

        LIMIT 10;

    """,


    # ------------------------------------------------------
    # 12. AVERAGE ORDER VALUE
    # ------------------------------------------------------

    "average_order_value": """

        WITH order_totals AS (

            SELECT

                oi.order_id,

                SUM(oi.price)
                    AS order_merchandise_total

            FROM order_items oi

            JOIN orders o
                ON oi.order_id = o.order_id

            WHERE o.order_status = 'delivered'

            GROUP BY oi.order_id

        )

        SELECT

            COUNT(*)
                AS delivered_orders_with_items,

            ROUND(
                AVG(order_merchandise_total),
                2
            ) AS avg_order_value_brl,

            ROUND(
                MIN(order_merchandise_total),
                2
            ) AS min_order_value_brl,

            ROUND(
                MAX(order_merchandise_total),
                2
            ) AS max_order_value_brl

        FROM order_totals;

    """

}


# ==========================================================
# DATABASE CONNECTION
# ==========================================================

def connect_database():

    logger.info("=" * 60)

    logger.info("CONNECTING TO POSTGRESQL")

    logger.info("=" * 60)

    try:

        connection = psycopg2.connect(
            **DATABASE_CONFIG
        )

        connection.set_session(
            readonly=True,
            autocommit=False
        )

        logger.info(
            "PostgreSQL connection established."
        )

        logger.info(
            f"Database: {DATABASE_CONFIG['dbname']}"
        )

        return connection

    except psycopg2.Error:

        logger.exception(
            "Database connection failed."
        )

        raise


# ==========================================================
# EXECUTE SQL QUERY
# ==========================================================

def execute_query(connection, query_name, query):

    logger.info("-" * 60)

    logger.info(
        f"Executing analysis: {query_name}"
    )

    start_time = time.perf_counter()

    with connection.cursor() as cursor:

        cursor.execute(query)

        columns = [
            description[0]
            for description in cursor.description
        ]

        rows = cursor.fetchall()

    dataframe = pd.DataFrame(
        rows,
        columns=columns
    )

    # Convert PostgreSQL Decimal values into
    # standard numeric Pandas columns.

    for column in dataframe.columns:

        if column in {
            "merchandise_revenue_brl",
            "freight_brl",
            "payment_value_brl",
            "value_share_pct",
            "review_share_pct",
            "repeat_buyer_rate_pct",
            "avg_delivery_days",
            "late_delivery_rate_pct",
            "avg_order_value_brl",
            "min_order_value_brl",
            "max_order_value_brl",
        }:

            dataframe[column] = pd.to_numeric(
                dataframe[column],
                errors="coerce"
            )

    elapsed = time.perf_counter() - start_time

    logger.info(
        f"Rows returned: {len(dataframe):,}"
    )

    logger.info(
        f"Execution time: {elapsed:.2f} seconds"
    )

    return dataframe


# ==========================================================
# SAVE ANALYSIS RESULTS
# ==========================================================

def save_analysis(query_name, dataframe):

    output_path = (
        ANALYSIS_DIR / f"{query_name}.csv"
    )

    dataframe.to_csv(
        output_path,
        index=False,
        encoding="utf-8"
    )

    logger.info(
        f"Saved: {output_path}"
    )

    return output_path


# ==========================================================
# CALCULATE KPI SUMMARY
# ==========================================================

def calculate_kpis(results):

    logger.info("=" * 60)

    logger.info("CALCULATING BUSINESS KPIs")

    logger.info("=" * 60)

    revenue = results["revenue_overview"].iloc[0]

    customers = results["unique_customers"].iloc[0]

    retention = results["customer_retention"].iloc[0]

    delivery = results["delivery_performance"].iloc[0]

    average_order = results["average_order_value"].iloc[0]

    satisfaction = results["customer_satisfaction"]

    positive_reviews = satisfaction.loc[
        satisfaction["review_score"].isin([4, 5]),
        "review_count"
    ].sum()

    total_reviews = satisfaction[
        "review_count"
    ].sum()

    positive_review_rate = (
        positive_reviews / total_reviews * 100
        if total_reviews > 0
        else 0
    )

    kpis = {

        "merchandise_revenue_brl":
            revenue["merchandise_revenue_brl"],

        "freight_brl":
            revenue["freight_brl"],

        "delivered_orders":
            revenue["delivered_orders"],

        "items_sold":
            revenue["items_sold"],

        "unique_buyers":
            customers["unique_buyers_all_orders"],

        "unique_buyers_delivered":
            customers["unique_buyers_delivered"],

        "repeat_buyers":
            retention["repeat_buyers"],

        "repeat_buyer_rate_pct":
            retention["repeat_buyer_rate_pct"],

        "average_order_value_brl":
            average_order["avg_order_value_brl"],

        "average_delivery_days":
            delivery["avg_delivery_days"],

        "late_delivery_rate_pct":
            delivery["late_delivery_rate_pct"],

        "positive_review_rate_pct":
            round(positive_review_rate, 2),

    }

    kpi_dataframe = pd.DataFrame(
        [
            {
                "metric": metric,
                "value": value
            }
            for metric, value in kpis.items()
        ]
    )

    save_analysis(
        "kpi_summary",
        kpi_dataframe
    )

    return kpi_dataframe


# ==========================================================
# VALIDATE ANALYTICAL RESULTS
# ==========================================================

def validate_results(results):

    logger.info("=" * 60)

    logger.info("VALIDATING ANALYTICAL RESULTS")

    logger.info("=" * 60)

    required = set(QUERIES)

    if set(results) != required:

        raise ValueError(
            "Some analytical results are missing."
        )

    for name, dataframe in results.items():

        if dataframe.empty:

            raise ValueError(
                f"Empty analytical result: {name}"
            )

    revenue = results["revenue_overview"].iloc[0]

    monthly = results["monthly_revenue"]

    monthly_total = monthly[
        "merchandise_revenue_brl"
    ].sum()

    revenue_total = float(
        revenue["merchandise_revenue_brl"]
    )

    if abs(monthly_total - revenue_total) > 0.01:

        raise ValueError(
            "Monthly revenue does not match "
            "total merchandise revenue."
        )

    monthly_orders = monthly[
        "delivered_orders"
    ].sum()

    if monthly_orders != revenue["delivered_orders"]:

        raise ValueError(
            "Monthly delivered orders do not match "
            "the revenue overview."
        )

    retention = results[
        "customer_retention"
    ].iloc[0]

    customers = results[
        "unique_customers"
    ].iloc[0]

    if (
        retention["unique_buyers"]
        != customers["unique_buyers_all_orders"]
    ):

        raise ValueError(
            "Customer counts are inconsistent."
        )

    logger.info(
        "All analytical consistency checks passed."
    )


# ==========================================================
# DISPLAY KPI DASHBOARD
# ==========================================================

def display_kpis(kpi_dataframe):

    logger.info("=" * 60)

    logger.info("OLIST BUSINESS KPI DASHBOARD")

    logger.info("=" * 60)

    print()

    for _, row in kpi_dataframe.iterrows():

        metric = row["metric"]

        value = row["value"]

        if pd.isna(value):

            formatted = "N/A"

        elif metric.endswith("_pct"):

            formatted = f"{float(value):,.2f}%"

        elif metric.endswith("_brl"):

            formatted = f"R$ {float(value):,.2f}"

        elif metric == "average_delivery_days":

            formatted = f"{float(value):,.2f} days"

        else:

            formatted = f"{int(value):,}"

        print(
            f"{metric:<35}: {formatted}"
        )

    print()


# ==========================================================
# GENERATE ANALYSIS REPORT
# ==========================================================

def generate_report(results, kpi_dataframe):

    logger.info("=" * 60)

    logger.info("GENERATING ANALYSIS REPORT")

    logger.info("=" * 60)

    report_path = (
        ANALYSIS_DIR / "analysis_report.txt"
    )

    lines = []

    lines.append(
        "OLIST E-COMMERCE ANALYTICS"
    )

    lines.append(
        "=" * 60
    )

    lines.append(
        "BUSINESS ANALYSIS REPORT"
    )

    lines.append(
        "=" * 60
    )

    lines.append("")

    lines.append(
        "DATA SOURCE: PostgreSQL / olist_ecommerce"
    )

    lines.append(
        "REVENUE DEFINITION: Delivered merchandise, "
        "excluding freight"
    )

    lines.append("")

    lines.append(
        "KEY PERFORMANCE INDICATORS"
    )

    lines.append("-" * 60)

    for _, row in kpi_dataframe.iterrows():

        lines.append(
            f"{row['metric']}: {row['value']}"
        )

    lines.append("")

    lines.append(
        "ANALYTICAL DATASETS"
    )

    lines.append("-" * 60)

    for name, dataframe in results.items():

        lines.append(
            f"{name}: {len(dataframe):,} rows"
        )

    lines.append("")

    lines.append(
        "NOTES"
    )

    lines.append("-" * 60)

    lines.append(
        "Monthly trends use order purchase dates."
    )

    lines.append(
        "The first and last months may be incomplete."
    )

    lines.append(
        "Customer retention counts repeat buyers "
        "within the available dataset."
    )

    lines.append(
        "Payment values are not added to "
        "merchandise revenue."
    )

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as report_file:

        report_file.write(
            "\n".join(lines) + "\n"
        )

    logger.info(
        f"Report saved: {report_path}"
    )


# ==========================================================
# MAIN ANALYSIS PIPELINE
# ==========================================================

def run_analysis():

    logger.info("=" * 60)

    logger.info("OLIST E-COMMERCE ANALYTICS")

    logger.info("PYTHON BUSINESS ANALYSIS PIPELINE")

    logger.info("=" * 60)

    start_time = time.perf_counter()

    connection = None

    results = {}

    try:

        connection = connect_database()

        for query_name, query in QUERIES.items():

            dataframe = execute_query(
                connection,
                query_name,
                query
            )

            results[query_name] = dataframe

        validate_results(results)

        # Export only after all checks pass.

        for query_name, dataframe in results.items():

            save_analysis(
                query_name,
                dataframe
            )

        kpi_dataframe = calculate_kpis(
            results
        )

        display_kpis(
            kpi_dataframe
        )

        generate_report(
            results,
            kpi_dataframe
        )

    finally:

        if connection is not None:

            connection.close()

            logger.info(
                "PostgreSQL connection closed."
            )

    elapsed = time.perf_counter() - start_time

    logger.info("=" * 60)

    logger.info("FINAL ANALYSIS SUMMARY")

    logger.info("=" * 60)

    logger.info(
        f"Analyses completed: {len(results)}"
    )

    logger.info(
        f"CSV files generated: {len(results) + 1}"
    )

    logger.info(
        f"Execution time: {elapsed:.2f} seconds"
    )

    logger.info(
        f"Output directory: {ANALYSIS_DIR}"
    )

    logger.info("=" * 60)

    logger.info(
        "ALL BUSINESS ANALYSES COMPLETED SUCCESSFULLY!"
    )

    logger.info("=" * 60)

    return results


# ==========================================================
# MAIN EXECUTION
# ==========================================================

def main():

    try:

        run_analysis()

    except Exception:

        logger.exception(
            "Business analysis pipeline failed."
        )

        sys.exit(1)


# ==========================================================
# SCRIPT ENTRY POINT
# ==========================================================

if __name__ == "__main__":
    main()