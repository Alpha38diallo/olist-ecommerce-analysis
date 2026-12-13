# 🛒 Olist E-Commerce Analytics

### End-to-End Data Engineering & Business Analytics Project

![Python](https://img.shields.io/badge/Python-3.x-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-orange)
![Status](https://img.shields.io/badge/Project-Completed-success)

---

## 📌 Project Overview

**Olist E-Commerce Analytics** is an end-to-end Data Engineering and Business Analytics project built using a real-world Brazilian e-commerce dataset.

The project demonstrates how raw transactional data can be transformed into meaningful business insights through a complete ETL pipeline.

The workflow includes:

- Data extraction from multiple CSV files
- Data cleaning and transformation using Python and Pandas
- Relational database modeling with PostgreSQL
- Efficient data loading using PostgreSQL COPY
- Business analysis using SQL
- Analytical processing using Python
- Professional data visualizations using Matplotlib

The objective is to analyze sales performance, customer behavior, product categories, payment methods, customer satisfaction, and geographic revenue distribution.

---

## 📊 Dataset Information

**Dataset:** Brazilian E-Commerce Public Dataset by Olist

**Source:** Kaggle

**Dataset URL:**

https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

**Country:** Brazil

**Period:** September 2016 to October 2018

The dataset contains historical information about orders, customers, products, sellers, payments, reviews, and geographic locations.

### Dataset Statistics

| Metric | Value |
|---|---:|
| Source datasets | 9 |
| Original records | 1,550,922 |
| Duplicate records removed | 261,831 |
| Processed records | 1,289,091 |
| PostgreSQL tables | 9 |
| SQL analyses | 12 |
| Python analytical datasets | 13 |
| Visualizations | 8 |

The record counts represent the combined number of rows across all datasets, not the number of unique orders.

---

## 🏗️ Project Architecture

```text
olist-ecommerce-analytics/
│
├── data/
│   │
│   ├── raw/
│   │   ├── olist_customers_dataset.csv
│   │   ├── olist_geolocation_dataset.csv
│   │   ├── olist_order_items_dataset.csv
│   │   ├── olist_order_payments_dataset.csv
│   │   ├── olist_order_reviews_dataset.csv
│   │   ├── olist_orders_dataset.csv
│   │   ├── olist_products_dataset.csv
│   │   ├── olist_sellers_dataset.csv
│   │   └── product_category_name_translation.csv
│   │
│   └── processed/
│       ├── clean_customers.csv
│       ├── clean_geolocation.csv
│       ├── clean_order_items.csv
│       ├── clean_order_payments.csv
│       ├── clean_order_reviews.csv
│       ├── clean_orders.csv
│       ├── clean_products.csv
│       ├── clean_sellers.csv
│       ├── clean_product_category_translation.csv
│       ├── transformation_report.csv
│       │
│       └── analysis/
│           ├── revenue_overview.csv
│           ├── monthly_revenue.csv
│           ├── monthly_orders.csv
│           ├── top_categories.csv
│           ├── top_sellers.csv
│           ├── unique_customers.csv
│           ├── customer_retention.csv
│           ├── payment_methods.csv
│           ├── customer_satisfaction.csv
│           ├── delivery_performance.csv
│           ├── geographic_revenue.csv
│           ├── average_order_value.csv
│           ├── kpi_summary.csv
│           └── analysis_report.txt
│
├── src/
│   ├── config.py
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   ├── analysis.py
│   └── visualization.py
│
├── sql/
│   ├── schema.sql
│   └── queries.sql
│
├── dashboard/
│   ├── 01_monthly_revenue.png
│   ├── 02_monthly_orders.png
│   ├── 03_top_categories.png
│   ├── 04_top_sellers.png
│   ├── 05_payment_methods.png
│   ├── 06_customer_satisfaction.png
│   ├── 07_geographic_revenue.png
│   └── 08_kpi_dashboard.png
│
├── README.md
├── requirements.txt
└── .gitignore
```

---

## ⚙️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data processing and automation |
| Pandas | Data cleaning and analysis |
| NumPy | Numerical operations |
| PostgreSQL | Relational data storage |
| SQL | Business intelligence queries |
| Psycopg2 | PostgreSQL database connectivity |
| Matplotlib | Data visualization |
| Git | Version control |
| GitHub | Project documentation and sharing |

---

# 🔄 ETL Pipeline

The project implements a complete Extract, Transform, Load workflow.

```text
Raw CSV Datasets
       |
       v
Data Extraction
       |
       v
Data Quality Assessment
       |
       v
Data Cleaning & Transformation
       |
       v
Processed CSV Files
       |
       v
PostgreSQL Database
       |
       v
SQL Business Analysis
       |
       v
Python Analytical Processing
       |
       v
Business KPI Reports
       |
       v
Data Visualizations
```

## 1. Data Extraction

**Script:** `src/extract.py`

The extraction process reads the nine source CSV files.

It performs initial data quality checks, including:

- Dataset dimensions
- Missing values
- Duplicate records
- Column information
- Memory usage
- File validation

### Extraction Results

| Metric | Value |
|---|---:|
| Datasets extracted | 9 |
| Total records | 1,550,922 |
| Missing values detected | 153,259 |
| Exact duplicate rows | 261,831 |

---

## 2. Data Transformation

**Script:** `src/transform.py`

The transformation process prepares the datasets for relational storage and business analysis.

Operations include:

- Removing exact duplicate rows
- Standardizing column names
- Correcting numeric data types
- Converting date columns
- Cleaning text fields
- Handling missing values
- Validating important identifiers
- Exporting processed CSV files

### Transformation Results

| Metric | Value |
|---|---:|
| Original records | 1,550,922 |
| Processed records | 1,289,091 |
| Duplicates removed | 261,831 |
| Remaining missing values | 6,746 |

Most duplicate records were found in the geolocation dataset.

Missing delivery dates were preserved where appropriate.

Missing review comments were replaced with empty strings.

Unknown product categories were labeled as `unknown`.

---

## 3. PostgreSQL Database

**SQL Script:** `sql/schema.sql`

The project uses PostgreSQL to store the cleaned transactional data.

### Database Tables

| Table | Records |
|---|---:|
| customers | 99,441 |
| geolocation | 738,332 |
| order_items | 112,650 |
| order_payments | 103,886 |
| order_reviews | 99,224 |
| orders | 99,441 |
| products | 32,951 |
| sellers | 3,095 |
| product_category_translation | 71 |
| **Total** | **1,289,091** |

The database includes:

- Primary keys
- Foreign keys
- Relational constraints
- Indexes
- Appropriate SQL data types

### Data Loading

**Script:** `src/load.py`

Data is loaded using PostgreSQL's `COPY` functionality.

The loading pipeline includes:

- CSV structure validation
- Dependency-aware table loading
- Transaction management
- Row-count verification
- Duplicate loading prevention
- Rollback on failure

### Loading Performance

**1,289,091 records loaded successfully in 15.69 seconds.**

All nine tables were populated successfully.

---

# 📈 Business Analytics

The project performs 12 SQL business analyses covering:

1. Total merchandise revenue
2. Monthly revenue trends
3. Monthly order activity
4. Top product categories
5. Top sellers
6. Unique customers
7. Repeat buyer rate
8. Payment methods
9. Customer satisfaction
10. Delivery performance
11. Geographic revenue
12. Average order value

The analytical results are exported using `src/analysis.py`.

---

# 🎯 Key Performance Indicators

| Business Metric | Result |
|---|---:|
| Merchandise Revenue | R$ 13,221,498.11 |
| Delivered Orders | 96,478 |
| Items Sold | 110,197 |
| Unique Buyers | 96,096 |
| Repeat Buyers | 2,997 |
| Repeat Buyer Rate | 3.12% |
| Average Order Value | R$ 137.04 |
| Average Delivery Time | 12.56 days |
| Late Delivery Rate | 6.77% |
| Positive Customer Reviews | 77.07% |

### KPI Definitions

- **Merchandise Revenue:** Total item prices for delivered orders, excluding freight.
- **Delivered Orders:** Distinct delivered orders containing order items.
- **Unique Buyers:** Distinct `customer_unique_id` values across all orders.
- **Repeat Buyer Rate:** Percentage of unique buyers with at least two orders in the dataset.
- **Average Order Value:** Average merchandise value per delivered order.
- **Late Delivery Rate:** Percentage of eligible delivered orders arriving after their estimated delivery date.
- **Positive Reviews:** Percentage of reviews with scores of four or five stars.

---

# 📊 Data Visualizations

Eight professional charts were created using Matplotlib.

The visualizations use modern gradient colors and high-resolution PNG exports.

## 1. Business Performance Dashboard

![Olist Business KPI Dashboard](dashboard/08_kpi_dashboard.png)

The dashboard summarizes eight major business indicators, including revenue, delivered orders, customer activity, average order value, and delivery performance.

---

## 2. Monthly Revenue Evolution

![Monthly E-Commerce Revenue](dashboard/01_monthly_revenue.png)

Monthly revenue analysis shows substantial growth throughout 2017.

**November 2017 recorded the highest monthly merchandise revenue: R$ 987,765.37.**

Months without records in the monthly SQL results are explicitly labeled `No data`.

This distinguishes missing monthly observations from recorded values of zero.

---

## 3. Top Product Categories

![Top Product Categories](dashboard/03_top_categories.png)

The highest-revenue product categories were:

| Rank | Category | Revenue |
|---|---|---:|
| 1 | Health & Beauty | R$ 1,233,131.72 |
| 2 | Watches & Gifts | R$ 1,166,176.98 |
| 3 | Bed, Bath & Table | R$ 1,023,434.76 |
| 4 | Sports & Leisure | R$ 954,852.55 |
| 5 | Computers & Accessories | R$ 888,724.61 |

Health & Beauty generated the highest merchandise revenue among product categories.

---

## 4. Geographic Revenue Distribution

![Geographic Revenue Distribution](dashboard/07_geographic_revenue.png)

Revenue is concentrated in several Brazilian states.

### Leading States

| State | Revenue |
|---|---:|
| São Paulo | R$ 5,067,633.16 |
| Rio de Janeiro | R$ 1,759,651.13 |
| Minas Gerais | R$ 1,552,481.83 |
| Rio Grande do Sul | R$ 728,897.47 |
| Paraná | R$ 666,063.51 |

São Paulo accounts for approximately 38.3% of total delivered merchandise revenue.

Geographic revenue is attributed to customer location rather than seller location.

---

## Additional Visualizations

The project also includes:

- [Monthly Order Activity](dashboard/02_monthly_orders.png)
- [Top 10 Sellers](dashboard/04_top_sellers.png)
- [Payment Method Distribution](dashboard/05_payment_methods.png)
- [Customer Satisfaction](dashboard/06_customer_satisfaction.png)

All eight visualizations are available in the `dashboard/` directory.

---

# 💡 Key Business Insights

## 1. Revenue Growth

The dataset shows strong growth in merchandise revenue throughout 2017.

November 2017 recorded the highest monthly revenue among delivered orders.

Revenue remained substantial during the observed months of 2018.

## 2. Product Performance

Health & Beauty, Watches & Gifts, and Bed, Bath & Table were the leading product categories by revenue.

These categories contributed significantly to overall merchandise sales.

## 3. Customer Retention

Only 3.12% of unique buyers placed at least two orders during the observed period.

This suggests that repeat purchasing was relatively uncommon within the available dataset.

However, this metric does not measure long-term customer loyalty beyond the dataset's observation period.

## 4. Customer Satisfaction

77.07% of customer reviews received four or five stars.

This indicates that positive ratings were common among recorded reviews.

## 5. Delivery Performance

The average delivery time was 12.56 days.

Approximately 6.77% of eligible deliveries arrived after their estimated delivery dates.

Delivery performance is an important operational metric for customer experience.

## 6. Geographic Concentration

São Paulo generated the largest share of delivered merchandise revenue.

Rio de Janeiro and Minas Gerais were also major contributors.

This highlights the geographic concentration of observed sales.

---

# 🚀 Installation and Setup

## Prerequisites

- Python 3
- PostgreSQL
- Git
- pip

## 1. Clone the Repository

```bash
git clone <repository-url>

cd olist-ecommerce-analytics
```

## 2. Create a Virtual Environment

```bash
python3 -m venv venv
```

Activate the environment on macOS or Linux:

```bash
source venv/bin/activate
```

## 3. Install Dependencies

```bash
python3 -m pip install -r requirements.txt
```

## 4. Download the Dataset

Download the Brazilian E-Commerce Public Dataset by Olist:

https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Extract the nine CSV files into:

```text
data/raw/
```

## 5. Create the PostgreSQL Database

```bash
createdb olist_ecommerce
```

## 6. Create Database Tables

```bash
psql -v ON_ERROR_STOP=1 -d olist_ecommerce -f sql/schema.sql
```

## 7. Run Data Extraction

```bash
python3 src/extract.py
```

## 8. Run Data Transformation

```bash
python3 src/transform.py
```

## 9. Load Data into PostgreSQL

```bash
python3 src/load.py
```

## 10. Execute SQL Analyses

```bash
psql -v ON_ERROR_STOP=1 -d olist_ecommerce -P pager=off -f sql/queries.sql
```

## 11. Run Python Analytics

```bash
python3 src/analysis.py
```

## 12. Generate Visualizations

```bash
python3 src/visualization.py
```

The eight charts will be generated in:

```text
dashboard/
```

---

# 🔍 Data Quality and Analytical Considerations

Several precautions were applied to ensure reliable analysis.

### Duplicate Handling

Exact duplicate records were removed during transformation.

### Missing Values

Missing values were handled according to their business meaning.

Missing delivery dates were not automatically replaced with artificial dates.

### Revenue Calculation

Merchandise revenue was calculated from order item prices for delivered orders.

Freight charges were excluded.

Payment totals were analyzed separately to avoid double counting.

### Customer Identification

The project uses `customer_unique_id` when calculating unique buyers and repeat purchases.

### Time Coverage

The dataset contains historical transactions from September 2016 to October 2018.

Some months have limited observations.

Missing months in monthly SQL results are displayed as `No data`.

### Data Limitations

- The dataset is historical and does not represent current market conditions.
- Some months may have incomplete coverage.
- Repeat purchase rates are limited to the observation period.
- Customer ratings do not establish the causes of satisfaction or dissatisfaction.
- Revenue does not represent business profit.
- The combined dataset row count is not a count of unique transactions.

---

# 🎓 Skills Demonstrated

This project demonstrates practical experience in:

### Data Engineering

- ETL pipeline development
- Data ingestion
- Data cleaning
- Data validation
- Relational database modeling
- PostgreSQL data loading
- Transaction management

### Data Analytics

- SQL business analysis
- KPI calculation
- Customer behavior analysis
- Revenue analysis
- Geographic analysis
- Data quality assessment

### Data Visualization

- Matplotlib
- Gradient color palettes
- Business dashboards
- Chart design
- Data storytelling

---

# 📌 Project Status

**Status: Completed**

The following components have been implemented:

- Data extraction
- Data transformation
- PostgreSQL database schema
- Database loading
- SQL business analysis
- Python analytical processing
- Business KPI reporting
- Eight data visualizations

---

# 👨‍💻 Author

**Alpha Diallo**

Data Analyst | Python Developer | Aspiring Data Engineer

Focused on building practical Data Engineering and Data Analytics projects using Python, SQL, PostgreSQL, ETL pipelines, and data visualization.

---

# 📚 Data Source

Olist Brazilian E-Commerce Public Dataset

Kaggle:

https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

The dataset is used for educational and portfolio purposes.

---

⭐ If you find this project useful, consider giving the repository a star!