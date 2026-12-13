"""
OLIST E-COMMERCE ANALYTICS
Professional Visualization Pipeline

Author: Alpha Diallo

Generate 8 high-resolution business charts.
"""

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt

from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.patches import FancyBboxPatch


# ==========================================================
# CONFIGURATION
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

ANALYSIS_DIR = BASE_DIR / "data" / "processed" / "analysis"
DASHBOARD_DIR = BASE_DIR / "dashboard"

DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)

DPI = 300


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
# COLORS
# ==========================================================

BACKGROUND = "#F6F8FC"
WHITE = "#FFFFFF"

DARK = "#172033"
MUTED = "#60718B"
GRID = "#E5EAF2"

BLUE = "#2563EB"
CYAN = "#06B6D4"
PURPLE = "#7C3AED"
PINK = "#EC4899"
GREEN = "#10B981"
ORANGE = "#F59E0B"
RED = "#EF4444"


plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "text.color": DARK,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "figure.facecolor": BACKGROUND,
    "axes.facecolor": WHITE,
    "savefig.facecolor": BACKGROUND,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.spines.bottom": False,
})


# ==========================================================
# LABELS
# ==========================================================

BRAZILIAN_STATES = {
    "SP": "São Paulo",
    "RJ": "Rio de Janeiro",
    "MG": "Minas Gerais",
    "RS": "Rio Grande do Sul",
    "PR": "Paraná",
    "SC": "Santa Catarina",
    "BA": "Bahia",
    "DF": "Distrito Federal",
    "GO": "Goiás",
    "ES": "Espírito Santo",
}

CATEGORY_NAMES = {
    "health_beauty": "Health & Beauty",
    "watches_gifts": "Watches & Gifts",
    "bed_bath_table": "Bed, Bath & Table",
    "sports_leisure": "Sports & Leisure",
    "computers_accessories": "Computers & Accessories",
    "furniture_decor": "Furniture & Decor",
    "housewares": "Housewares",
    "cool_stuff": "Cool Stuff",
    "auto": "Auto",
    "toys": "Toys",
}


# ==========================================================
# DATA HELPERS
# ==========================================================

def load_csv(filename, required_columns):

    path = ANALYSIS_DIR / filename

    if not path.is_file():
        raise FileNotFoundError(
            f"Missing analysis file: {path}"
        )

    df = pd.read_csv(path)

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(
            f"{filename}: missing columns {sorted(missing)}"
        )

    if df.empty:
        raise ValueError(
            f"Empty dataset: {filename}"
        )

    return df


def convert_numeric(df, columns):

    df = df.copy()

    for column in columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        )

    return df


def gradient_colors(count, start=BLUE, end=CYAN):

    cmap = LinearSegmentedColormap.from_list(
        "olist_gradient",
        [start, end]
    )

    return cmap(
        np.linspace(0, 1, max(count, 2))
    )[:count]


def format_number(value):

    return f"{value:,.0f}".replace(",", " ")


def format_money(value):

    if abs(value) >= 1_000_000:
        return f"R$ {value / 1_000_000:.2f}M"

    if abs(value) >= 1_000:
        return f"R$ {value / 1_000:.1f}K"

    return f"R$ {value:,.0f}"


def style_axis(ax, grid_axis="y"):

    ax.set_axisbelow(True)

    ax.grid(
        axis=grid_axis,
        color=GRID,
        linewidth=0.9,
        alpha=0.85
    )

    ax.tick_params(
        axis="both",
        length=0,
        pad=8
    )


def add_title(fig, title, subtitle):

    fig.text(
        0.09, 0.945,
        title,
        fontsize=21,
        fontweight="bold",
        color=DARK,
        va="top"
    )

    fig.text(
        0.09, 0.893,
        subtitle,
        fontsize=11,
        color=MUTED,
        va="top"
    )


def add_footer(fig, text):

    fig.text(
        0.03, 0.025,
        text,
        fontsize=8.5,
        color=MUTED
    )


def save_chart(fig, filename):

    output = DASHBOARD_DIR / filename

    fig.savefig(
        output,
        dpi=DPI,
        bbox_inches="tight",
        facecolor=BACKGROUND
    )

    plt.close(fig)

    logger.info(f"Chart saved: {output}")


# ==========================================================
# MONTHLY DATA WITH MISSING MONTHS
# ==========================================================

def prepare_monthly_data(df):

    df = df.copy()

    df["month"] = pd.to_datetime(
        df["month"],
        format="%Y-%m",
        errors="raise"
    )

    df = df.set_index("month").sort_index()

    if df.index.has_duplicates:
        raise ValueError("Duplicate months detected")

    complete_dates = pd.date_range(
        start=df.index.min(),
        end=df.index.max(),
        freq="MS"
    )

    # Preserve missing months as NaN.
    # Do not replace missing records with zero.

    return df.reindex(complete_dates)


def mark_missing_months(ax, missing_mask):

    positions = np.where(
        np.asarray(missing_mask, dtype=bool)
    )[0]

    for position in positions:

        ax.axvspan(
            position - 0.42,
            position + 0.42,
            color="#F1F5F9",
            alpha=0.95,
            zorder=0
        )

        ax.annotate(
            "No data",
            xy=(position, 0),
            xytext=(0, 15),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color=RED,
            rotation=90
        )


# ==========================================================
# 01. MONTHLY REVENUE
# ==========================================================

def plot_monthly_revenue():

    logger.info("Generating 01 - Monthly Revenue")

    df = load_csv(
        "monthly_revenue.csv",
        ["month", "merchandise_revenue_brl"]
    )

    df = convert_numeric(
        df,
        ["merchandise_revenue_brl"]
    )

    df = prepare_monthly_data(df)

    values = df[
        "merchandise_revenue_brl"
    ].to_numpy(dtype=float)

    x = np.arange(len(df))

    valid = np.isfinite(values)
    missing = ~valid

    fig, ax = plt.subplots(figsize=(15, 7))

    fig.subplots_adjust(
        left=0.09,
        right=0.97,
        top=0.79,
        bottom=0.21
    )

    colors = gradient_colors(len(df), BLUE, CYAN)

    ax.bar(
        x[valid],
        values[valid],
        color=colors[valid],
        width=0.75,
        zorder=3
    )

    mark_missing_months(ax, missing)

    if valid.any():

        valid_positions = x[valid]
        valid_values = values[valid]

        peak_index = int(np.argmax(valid_values))

        peak_position = valid_positions[peak_index]
        peak_value = valid_values[peak_index]

        ax.annotate(
            format_money(peak_value),
            xy=(peak_position, peak_value),
            xytext=(0, 12),
            textcoords="offset points",
            ha="center",
            fontsize=11,
            fontweight="bold",
            color=PURPLE
        )

        ax.set_ylim(0, peak_value * 1.20)

    ax.set_xticks(x)

    ax.set_xticklabels(
        df.index.strftime("%b %Y"),
        rotation=55,
        ha="right",
        fontsize=8.5
    )

    ax.yaxis.set_major_formatter(
        FuncFormatter(
            lambda value, position:
            f"R$ {value / 1_000_000:.1f}M"
        )
    )

    style_axis(ax)

    add_title(
        fig,
        "Monthly E-Commerce Revenue",
        "Delivered orders | Merchandise revenue excluding freight"
    )

    add_footer(
        fig,
        "Source: Olist | No data = no monthly SQL record | Boundary months may be partial"
    )

    save_chart(
        fig,
        "01_monthly_revenue.png"
    )


# ==========================================================
# 02. MONTHLY ORDERS
# ==========================================================

def plot_monthly_orders():

    logger.info("Generating 02 - Monthly Orders")

    df = load_csv(
        "monthly_orders.csv",
        [
            "month",
            "total_orders",
            "delivered",
            "canceled",
            "other_status"
        ]
    )

    df = convert_numeric(
        df,
        [
            "total_orders",
            "delivered",
            "canceled",
            "other_status"
        ]
    )

    df = prepare_monthly_data(df)

    x = np.arange(len(df))

    missing = df["total_orders"].isna().to_numpy()

    delivered = df["delivered"].fillna(0).to_numpy()
    other = df["other_status"].fillna(0).to_numpy()
    canceled = df["canceled"].fillna(0).to_numpy()

    valid = ~missing

    fig, ax = plt.subplots(figsize=(15, 7))

    fig.subplots_adjust(
        left=0.09,
        right=0.97,
        top=0.76,
        bottom=0.21
    )

    colors = gradient_colors(len(df), BLUE, CYAN)

    ax.bar(
        x[valid],
        delivered[valid],
        color=colors[valid],
        width=0.75,
        label="Delivered"
    )

    ax.bar(
        x[valid],
        other[valid],
        bottom=delivered[valid],
        color=ORANGE,
        width=0.75,
        label="Other status"
    )

    ax.bar(
        x[valid],
        canceled[valid],
        bottom=(
            delivered[valid] + other[valid]
        ),
        color=RED,
        width=0.75,
        label="Canceled"
    )

    mark_missing_months(ax, missing)

    ax.set_xticks(x)

    ax.set_xticklabels(
        df.index.strftime("%b %Y"),
        rotation=55,
        ha="right",
        fontsize=8.5
    )

    ax.yaxis.set_major_locator(
        MaxNLocator(integer=True)
    )

    ax.yaxis.set_major_formatter(
        FuncFormatter(
            lambda value, position:
            format_number(value)
        )
    )

    style_axis(ax)

    ax.legend(
        loc="lower left",
        bbox_to_anchor=(0, 1.005),
        ncol=3,
        frameon=False,
        fontsize=10
    )

    add_title(
        fig,
        "Monthly Order Activity",
        "Orders by purchase month and recorded status"
    )

    add_footer(
        fig,
        "Source: Olist | No data = no monthly SQL record | Boundary months may be incomplete"
    )

    save_chart(
        fig,
        "02_monthly_orders.png"
    )


# ==========================================================
# HORIZONTAL RANKING HELPER
# ==========================================================

def plot_horizontal_ranking(
    df,
    labels,
    title,
    subtitle,
    filename,
    start_color=CYAN,
    end_color=PURPLE,
    left_margin=0.28
):

    values = df[
        "merchandise_revenue_brl"
    ].to_numpy(dtype=float)

    y = np.arange(len(values))

    fig, ax = plt.subplots(figsize=(13, 7.5))

    fig.subplots_adjust(
        left=left_margin,
        right=0.96,
        top=0.82,
        bottom=0.12
    )

    ax.barh(
        y,
        values,
        color=gradient_colors(
            len(values),
            start_color,
            end_color
        ),
        height=0.64
    )

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10.5)

    maximum = max(values)

    ax.set_xlim(0, maximum * 1.34)

    for position, value in zip(y, values):

        ax.text(
            value + maximum * 0.018,
            position,
            format_money(value),
            va="center",
            fontsize=10,
            fontweight="bold"
        )

    if maximum >= 1_000_000:

        formatter = FuncFormatter(
            lambda value, position:
            f"{value / 1_000_000:.1f}M"
        )

    else:

        formatter = FuncFormatter(
            lambda value, position:
            f"{value / 1_000:.0f}K"
        )

    ax.xaxis.set_major_formatter(formatter)

    style_axis(ax, "x")

    add_title(fig, title, subtitle)

    add_footer(
        fig,
        "Source: Olist | Delivered merchandise revenue excludes freight"
    )

    save_chart(fig, filename)


# ==========================================================
# 03. TOP CATEGORIES
# ==========================================================

def plot_top_categories():

    logger.info("Generating 03 - Top Categories")

    df = load_csv(
        "top_categories.csv",
        ["category", "merchandise_revenue_brl"]
    )

    df = convert_numeric(
        df,
        ["merchandise_revenue_brl"]
    )

    df = df.sort_values(
        "merchandise_revenue_brl"
    )

    labels = [
        CATEGORY_NAMES.get(
            str(category),
            str(category).replace("_", " ").title()
        )
        for category in df["category"]
    ]

    plot_horizontal_ranking(
        df=df,
        labels=labels,
        title="Top 10 Product Categories",
        subtitle="Ranking by delivered merchandise revenue",
        filename="03_top_categories.png",
        start_color=CYAN,
        end_color=PURPLE,
        left_margin=0.29
    )


# ==========================================================
# 04. TOP SELLERS
# ==========================================================

def plot_top_sellers():

    logger.info("Generating 04 - Top Sellers")

    df = load_csv(
        "top_sellers.csv",
        [
            "seller_id",
            "seller_state",
            "merchandise_revenue_brl"
        ]
    )

    df = convert_numeric(
        df,
        ["merchandise_revenue_brl"]
    )

    df = df.sort_values(
        "merchandise_revenue_brl"
    )

    ranking = df.sort_values(
        "merchandise_revenue_brl",
        ascending=False
    )

    seller_ranks = {
        seller_id: rank
        for rank, seller_id in enumerate(
            ranking["seller_id"],
            start=1
        )
    }

    labels = [
        f"Seller {seller_ranks[seller_id]:02d} ({state})"
        for seller_id, state in zip(
            df["seller_id"],
            df["seller_state"]
        )
    ]

    plot_horizontal_ranking(
        df=df,
        labels=labels,
        title="Top 10 Sellers by Revenue",
        subtitle="Seller ranking | State shown in parentheses",
        filename="04_top_sellers.png",
        start_color=BLUE,
        end_color=PURPLE,
        left_margin=0.24
    )


# ==========================================================
# 05. PAYMENT METHODS
# ==========================================================

def plot_payment_methods():

    logger.info("Generating 05 - Payment Methods")

    df = load_csv(
        "payment_methods.csv",
        ["payment_type", "payment_value_brl"]
    )

    df = convert_numeric(
        df,
        ["payment_value_brl"]
    )

    df = df[
        df["payment_value_brl"] > 0
    ].copy()

    df = df.sort_values(
        "payment_value_brl",
        ascending=False
    )

    if df.empty:
        raise ValueError("No positive payment values")

    labels = (
        df["payment_type"]
        .astype(str)
        .str.replace("_", " ", regex=False)
        .str.title()
        .tolist()
    )

    values = df[
        "payment_value_brl"
    ].to_numpy(dtype=float)

    colors = [
        BLUE,
        CYAN,
        PURPLE,
        PINK,
        ORANGE
    ][:len(values)]

    fig, ax = plt.subplots(figsize=(12, 7))

    fig.subplots_adjust(
        left=0.08,
        right=0.77,
        top=0.80,
        bottom=0.11
    )

    wedges, _ = ax.pie(
        values,
        colors=colors,
        startangle=90,
        counterclock=False,
        wedgeprops={
            "width": 0.35,
            "edgecolor": WHITE,
            "linewidth": 3
        }
    )

    ax.text(
        0, 0.13,
        "PAYMENTS",
        ha="center",
        fontsize=11,
        fontweight="bold",
        color=MUTED
    )

    ax.text(
        0, -0.12,
        format_money(values.sum()),
        ha="center",
        fontsize=19,
        fontweight="bold"
    )

    percentages = values / values.sum() * 100

    legend_labels = [
        f"{label} | {percentage:.1f}%"
        for label, percentage in zip(
            labels,
            percentages
        )
    ]

    ax.legend(
        wedges,
        legend_labels,
        loc="center left",
        bbox_to_anchor=(1.0, 0.5),
        frameon=False,
        fontsize=11
    )

    add_title(
        fig,
        "Payment Method Distribution",
        "Share of total payment value | All order statuses"
    )

    add_footer(
        fig,
        "Source: Olist | Payment totals differ from delivered merchandise revenue"
    )

    save_chart(
        fig,
        "05_payment_methods.png"
    )


# ==========================================================
# 06. CUSTOMER SATISFACTION
# ==============================================

def plot_customer_satisfaction():

    logger.info("Generating 06 - Customer Satisfaction")

    df = load_csv(
        "customer_satisfaction.csv",
        ["review_score", "review_count"]
    )

    df = convert_numeric(
        df,
        ["review_score", "review_count"]
    )

    df = df.sort_values("review_score")

    scores = df[
        "review_score"
    ].astype(int).to_numpy()

    values = df[
        "review_count"
    ].to_numpy(dtype=float)

    total = values.sum()

    if total <= 0:
        raise ValueError("No review records available")

    color_map = {
        1: RED,
        2: ORANGE,
        3: "#FACC15",
        4: CYAN,
        5: GREEN
    }

    colors = [
        color_map.get(score, BLUE)
        for score in scores
    ]

    fig, ax = plt.subplots(figsize=(12, 7))

    fig.subplots_adjust(
        left=0.10,
        right=0.97,
        top=0.80,
        bottom=0.17
    )

    bars = ax.bar(
        scores,
        values,
        color=colors,
        width=0.63
    )

    ax.set_xticks(scores)

    ax.set_xticklabels(
        [str(score) for score in scores]
    )

    ax.set_xlabel(
        "Customer rating (stars)",
        labelpad=12
    )

    ax.set_ylabel(
        "Number of reviews",
        labelpad=12
    )

    maximum = max(values)

    ax.set_ylim(0, maximum * 1.22)

    for bar, value in zip(bars, values):

        percentage = value / total * 100

        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + maximum * 0.02,
            f"{percentage:.1f}%\n({format_number(value)})",
            ha="center",
            fontsize=10,
            fontweight="bold"
        )

    ax.yaxis.set_major_formatter(
        FuncFormatter(
            lambda value, position:
            format_number(value)
        )
    )

    style_axis(ax)

    add_title(
        fig,
        "Customer Satisfaction Distribution",
        "Review scores from 1 to 5 stars"
    )

    add_footer(
        fig,
        "Source: Olist | All reviews | Positive reviews = 4-5 stars"
    )

    save_chart(
        fig,
        "06_customer_satisfaction.png"
    )


# ==========================================================
# 07. GEOGRAPHIC REVENUE
# ==========================================================

def plot_geographic_revenue():

    logger.info("Generating 07 - Geographic Revenue")

    df = load_csv(
        "geographic_revenue.csv",
        [
            "customer_state",
            "merchandise_revenue_brl"
        ]
    )

    df = convert_numeric(
        df,
        ["merchandise_revenue_brl"]
    )

    df = df.sort_values(
        "merchandise_revenue_brl"
    )

    labels = [
        (
            f"{BRAZILIAN_STATES.get(state, state)} "
            f"({state})"
        )
        for state in df["customer_state"].astype(str)
    ]

    plot_horizontal_ranking(
        df=df,
        labels=labels,
        title="Top 10 Brazilian States by Revenue",
        subtitle="Revenue attributed to customer location | Delivered orders",
        filename="07_geographic_revenue.png",
        start_color=CYAN,
        end_color=BLUE,
        left_margin=0.29
    )


# ==========================================================
# 08. KPI DASHBOARD
# ==========================================================

def plot_kpi_dashboard():

    logger.info("Generating 08 - KPI Dashboard")

    df = load_csv(
        "kpi_summary.csv",
        ["metric", "value"]
    )

    kpis = dict(
        zip(
            df["metric"],
            pd.to_numeric(
                df["value"],
                errors="raise"
            )
        )
    )

    cards = [
        (
            "MERCHANDISE REVENUE",
            format_money(
                kpis["merchandise_revenue_brl"]
            ),
            BLUE
        ),
        (
            "DELIVERED ORDERS",
            format_number(
                kpis["delivered_orders"]
            ),
            CYAN
        ),
        (
            "UNIQUE BUYERS",
            format_number(
                kpis["unique_buyers"]
            ),
            PURPLE
        ),
        (
            "AVERAGE ORDER VALUE",
            f"R$ {kpis['average_order_value_brl']:,.2f}",
            PINK
        ),
        (
            "REPEAT BUYER RATE",
            f"{kpis['repeat_buyer_rate_pct']:.2f}%",
            GREEN
        ),
        (
            "AVERAGE DELIVERY TIME",
            f"{kpis['average_delivery_days']:.2f} days",
            ORANGE
        ),
        (
            "LATE DELIVERY RATE",
            f"{kpis['late_delivery_rate_pct']:.2f}%",
            RED
        ),
        (
            "POSITIVE REVIEWS",
            f"{kpis['positive_review_rate_pct']:.2f}%",
            GREEN
        )
    ]

    fig, ax = plt.subplots(figsize=(15, 9))

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.05, 0.94,
        "OLIST E-COMMERCE",
        fontsize=25,
        fontweight="bold",
        color=DARK
    )

    ax.text(
        0.05, 0.885,
        "Business Performance Dashboard",
        fontsize=14,
        color=MUTED
    )

    ax.text(
        0.05, 0.845,
        "Historical Brazilian e-commerce data | 2016-2018",
        fontsize=10,
        color=MUTED
    )

    card_width = 0.425
    card_height = 0.148

    gap_x = 0.035
    gap_y = 0.028

    start_y = 0.78

    for index, (label, value, color) in enumerate(cards):

        row, column = divmod(index, 2)

        x = (
            0.05
            + column * (card_width + gap_x)
        )

        y = (
            start_y
            - row * (card_height + gap_y)
            - card_height
        )

        card = FancyBboxPatch(
            (x, y),
            card_width,
            card_height,
            boxstyle=(
                "round,pad=0.012,"
                "rounding_size=0.018"
            ),
            linewidth=0,
            facecolor=WHITE,
            transform=ax.transAxes
        )

        ax.add_patch(card)

        accent = FancyBboxPatch(
            (x + 0.014, y + 0.026),
            0.009,
            card_height - 0.052,
            boxstyle="round,pad=0.001",
            linewidth=0,
            facecolor=color,
            transform=ax.transAxes
        )

        ax.add_patch(accent)

        ax.text(
            x + 0.047,
            y + 0.100,
            label,
            transform=ax.transAxes,
            fontsize=10,
            fontweight="bold",
            color=MUTED
        )

        ax.text(
            x + 0.047,
            y + 0.044,
            value,
            transform=ax.transAxes,
            fontsize=21,
            fontweight="bold",
            color=color
        )

    ax.text(
        0.05,
        0.055,
        (
            "Revenue excludes freight | "
            "Positive reviews = 4-5 stars"
        ),
        fontsize=10,
        color=MUTED
    )

    fig.text(
        0.05,
        0.018,
        (
            "Source: Olist | "
            "Buyers and repeat rate: all orders; "
            "revenue and AOV: delivered orders"
        ),
        fontsize=9,
        color=MUTED
    )

    save_chart(
        fig,
        "08_kpi_dashboard.png"
    )


# ==========================================================
# MAIN PIPELINE
# ==========================================================

def generate_visualizations():

    logger.info("=" * 60)
    logger.info("OLIST E-COMMERCE ANALYTICS")
    logger.info("VISUALIZATION PIPELINE")
    logger.info("=" * 60)

    if not ANALYSIS_DIR.is_dir():
        raise FileNotFoundError(
            f"Analysis directory not found: {ANALYSIS_DIR}"
        )

    charts = [
        plot_monthly_revenue,
        plot_monthly_orders,
        plot_top_categories,
        plot_top_sellers,
        plot_payment_methods,
        plot_customer_satisfaction,
        plot_geographic_revenue,
        plot_kpi_dashboard
    ]

    for chart_function in charts:
        chart_function()

    logger.info("=" * 60)
    logger.info(f"Charts generated: {len(charts)}")
    logger.info(f"Output directory: {DASHBOARD_DIR}")
    logger.info(
        "ALL VISUALIZATIONS GENERATED SUCCESSFULLY!"
    )
    logger.info("=" * 60)


# ==========================================================
# ENTRY POINT
# ==========================================================

def main():

    try:
        generate_visualizations()

    except Exception:
        logger.exception(
            "Visualization pipeline failed."
        )
        sys.exit(1)


if __name__ == "__main__":
    main()