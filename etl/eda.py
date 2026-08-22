# ============================================
# SmartRetail 360 — Night 3
# File: etl/eda.py
# Purpose: Create 3 EDA business charts
# ============================================

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import json
import os
from sqlalchemy import create_engine, text

# ─────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
DB_PATH = os.path.join(
    BASE_DIR, "outputs", "smartretail.db"
)
REVIEWS_PATH = os.path.join(
    BASE_DIR, "data", "reviews.json"
)
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

# Global chart styling
sns.set_theme(style="darkgrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 11


# ─────────────────────────────────────────
# LOAD DATA FROM SQLITE
# ─────────────────────────────────────────
def load_sales_data():
    print("\n" + "="*55)
    print("📦 LOADING SALES DATA FROM SQLITE")
    print("="*55)

    engine = create_engine(f'sqlite:///{DB_PATH}')

    with engine.connect() as conn:
        df = pd.read_sql(
            text("SELECT * FROM sales"), conn
        )

    df['date'] = pd.to_datetime(df['date'])
    print(f"✅ Rows loaded: {len(df)}")
    return df


# ─────────────────────────────────────────
# CHART 1: TOP PRODUCTS BY REVENUE
# Business question:
# "Which products make us most money?"
# ─────────────────────────────────────────
def chart_top_products(df):
    print("\n" + "="*55)
    print("📊 CHART 1: TOP PRODUCTS BY REVENUE")
    print("="*55)

    # Group by product name
    # Sum all revenue for each product
    product_revenue = df.groupby(
        'product_name'
    )['revenue'].sum().sort_values(ascending=True)

    # Create figure
    fig, ax = plt.subplots(figsize=(12, 7))

    # Color palette
    colors = sns.color_palette(
        "viridis", len(product_revenue)
    )

    # Horizontal bar chart
    # Better than vertical when labels are long
    bars = ax.barh(
        product_revenue.index,
        product_revenue.values,
        color=colors,
        edgecolor='white',
        linewidth=0.8,
        height=0.6
    )

    # Add $ value labels at end of each bar
    for bar, value in zip(bars, product_revenue.values):
        ax.text(
            bar.get_width() + 15,
            bar.get_y() + bar.get_height() / 2,
            f'${value:.0f}',
            va='center',
            fontsize=10,
            fontweight='bold',
            color='#333333'
        )

    # Chart labels
    ax.set_xlabel(
        'Total Revenue ($)',
        fontsize=13,
        labelpad=10
    )
    ax.set_title(
        '🏆 Top Products by Total Revenue\n'
        'SmartRetail 360 — Sales Performance',
        fontsize=15,
        fontweight='bold',
        pad=20
    )
    ax.set_xlim(0, product_revenue.max() * 1.2)

    plt.tight_layout()

    # Save chart
    save_path = os.path.join(
        OUTPUT_DIR, "chart1_top_products.png"
    )
    plt.savefig(save_path, dpi=150,
                bbox_inches='tight',
                facecolor='white')
    plt.close()

    print(f"✅ Saved: chart1_top_products.png")
    print(f"\n🏆 Revenue ranking:")
    top = product_revenue.sort_values(ascending=False)
    for i, (product, rev) in enumerate(top.items(), 1):
        print(f"   {i:2}. {product:<25} ${rev:.2f}")


# ─────────────────────────────────────────
# CHART 2: MONTHLY SALES TREND
# Business question:
# "When are our sales highest/lowest?"
# ─────────────────────────────────────────
def chart_monthly_trend(df):
    print("\n" + "="*55)
    print("📈 CHART 2: MONTHLY SALES TREND")
    print("="*55)

    # Group by month
    df['month_period'] = df['date'].dt.to_period('M')
    monthly = df.groupby('month_period').agg(
        revenue=('revenue', 'sum'),
        orders=('product_id', 'count')
    ).reset_index()
    monthly['month_str'] = monthly[
        'month_period'
    ].astype(str)

    fig, ax1 = plt.subplots(figsize=(13, 6))

    # Line 1 — Revenue (blue)
    color_rev = '#1976D2'
    ax1.plot(
        monthly['month_str'],
        monthly['revenue'],
        color=color_rev,
        linewidth=2.5,
        marker='o',
        markersize=9,
        label='Revenue ($)',
        zorder=3
    )
    ax1.fill_between(
        monthly['month_str'],
        monthly['revenue'],
        alpha=0.15,
        color=color_rev
    )

    # Add revenue labels
    for i, row in monthly.iterrows():
        ax1.annotate(
            f"${row['revenue']:.0f}",
            (row['month_str'], row['revenue']),
            textcoords="offset points",
            xytext=(0, 12),
            ha='center',
            fontsize=9,
            color=color_rev,
            fontweight='bold'
        )

    ax1.set_xlabel('Month', fontsize=13)
    ax1.set_ylabel(
        'Total Revenue ($)',
        color=color_rev,
        fontsize=13
    )
    ax1.tick_params(
        axis='y', labelcolor=color_rev
    )

    # Line 2 — Orders (red dashed)
    ax2 = ax1.twinx()
    color_ord = '#E53935'
    ax2.plot(
        monthly['month_str'],
        monthly['orders'],
        color=color_ord,
        linewidth=2,
        marker='s',
        markersize=7,
        linestyle='--',
        label='Orders',
        zorder=2
    )
    ax2.set_ylabel(
        'Number of Orders',
        color=color_ord,
        fontsize=13
    )
    ax2.tick_params(
        axis='y', labelcolor=color_ord
    )

    # Combined legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(
        lines1 + lines2,
        labels1 + labels2,
        loc='upper left',
        fontsize=11
    )

    plt.title(
        '📈 Monthly Sales Trend\n'
        'Revenue & Orders — Jan to Jun 2024',
        fontsize=15,
        fontweight='bold',
        pad=20
    )
    plt.xticks(rotation=15)
    plt.tight_layout()

    save_path = os.path.join(
        OUTPUT_DIR, "chart2_monthly_trend.png"
    )
    plt.savefig(save_path, dpi=150,
                bbox_inches='tight',
                facecolor='white')
    plt.close()

    print(f"✅ Saved: chart2_monthly_trend.png")
    best = monthly.loc[monthly['revenue'].idxmax()]
    worst = monthly.loc[monthly['revenue'].idxmin()]
    print(f"\n📈 Best month  : {best['month_str']} "
          f"(${best['revenue']:.2f})")
    print(f"📉 Worst month : {worst['month_str']} "
          f"(${worst['revenue']:.2f})")


# ─────────────────────────────────────────
# CHART 3: REVIEW RATING DISTRIBUTION
# Business question:
# "How happy are our customers overall?"
# ─────────────────────────────────────────
def chart_ratings():
    print("\n" + "="*55)
    print("⭐ CHART 3: REVIEW RATING DISTRIBUTION")
    print("="*55)

    # Load reviews from JSON
    with open(REVIEWS_PATH) as f:
        reviews = json.load(f)

    df = pd.DataFrame(reviews)

    # Count each rating
    rating_counts = df['rating'].value_counts(
    ).sort_index()

    # Colors: red=bad, green=good
    colors = [
        '#F44336',  # 1 star - red
        '#FF7043',  # 2 star - orange red
        '#FFC107',  # 3 star - yellow
        '#8BC34A',  # 4 star - light green
        '#4CAF50'   # 5 star - green
    ]

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(14, 6)
    )

    # LEFT: Bar chart
    counts = [rating_counts.get(i, 0)
              for i in range(1, 6)]
    bars = ax1.bar(
        range(1, 6),
        counts,
        color=colors,
        edgecolor='white',
        linewidth=1.5,
        width=0.6
    )

    # Value on top of each bar
    for bar, count in zip(bars, counts):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.15,
            str(count),
            ha='center',
            fontweight='bold',
            fontsize=13
        )

    ax1.set_xticks(range(1, 6))
    ax1.set_xticklabels(
        ['1⭐\nTerrible', '2⭐\nBad',
         '3⭐\nOkay', '4⭐\nGood',
         '5⭐\nExcellent'],
        fontsize=10
    )
    ax1.set_ylabel('Number of Reviews', fontsize=12)
    ax1.set_title(
        'Rating Count\n(Bar Chart)',
        fontweight='bold', fontsize=13
    )
    ax1.set_ylim(0, max(counts) * 1.2)

    # RIGHT: Pie chart
    labels = [f'{i}⭐  ({counts[i-1]})'
              for i in range(1, 6)]
    wedges, texts, autotexts = ax2.pie(
        counts,
        labels=labels,
        colors=colors,
        autopct='%1.1f%%',
        startangle=140,
        pctdistance=0.75,
        wedgeprops=dict(
            edgecolor='white', linewidth=2
        )
    )
    for t in autotexts:
        t.set_fontsize(10)
        t.set_fontweight('bold')

    ax2.set_title(
        'Rating Share\n(Pie Chart)',
        fontweight='bold', fontsize=13
    )

    # Summary stats
    avg = df['rating'].mean()
    positive = sum(counts[3:])
    negative = sum(counts[:2])

    fig.suptitle(
        f'⭐ Customer Satisfaction Analysis  |  '
        f'Average: {avg:.2f}/5.0  |  '
        f'Positive: {positive}  |  '
        f'Negative: {negative}',
        fontsize=13,
        fontweight='bold',
        y=1.02
    )

    plt.tight_layout()
    save_path = os.path.join(
        OUTPUT_DIR,
        "chart3_rating_distribution.png"
    )
    plt.savefig(save_path, dpi=150,
                bbox_inches='tight',
                facecolor='white')
    plt.close()

    print(f"✅ Saved: chart3_rating_distribution.png")
    print(f"\n⭐ Average rating   : {avg:.2f}/5.0")
    print(f"😊 Positive (4-5⭐) : {positive} reviews")
    print(f"😐 Neutral  (3⭐)   : {counts[2]} reviews")
    print(f"😞 Negative (1-2⭐) : {negative} reviews")


# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 SmartRetail 360 — Night 3: EDA")
    print("=" * 55)

    df = load_sales_data()
    chart_top_products(df)
    chart_monthly_trend(df)
    chart_ratings()

    print("\n" + "="*55)
    print("✅ NIGHT 3 EDA COMPLETE!")
    print("="*55)
    print(f"   chart1_top_products.png        ✅")
    print(f"   chart2_monthly_trend.png       ✅")
    print(f"   chart3_rating_distribution.png ✅")
    print(f"   All saved in outputs/ folder")
    print("="*55)
    print("\n📌 Next: Night 4 — ML Model Training")