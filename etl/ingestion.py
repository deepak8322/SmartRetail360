# ============================================
# SmartRetail 360 — Night 1
# File: etl/ingestion.py
# Purpose: Read and inspect raw data files
# ============================================

import pandas as pd      # for reading CSV
import json              # for reading JSON
import os                # for file paths

# ─────────────────────────────────────────
# FILE PATHS
# os.path.abspath = get full file path
# os.path.dirname = get folder of this file
# ─────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALES_PATH = os.path.join(BASE_DIR, "data", "sales_data.csv")
REVIEWS_PATH = os.path.join(BASE_DIR, "data", "reviews.json")


# ─────────────────────────────────────────
# FUNCTION 1: Load Sales Data
# ─────────────────────────────────────────
def load_sales_data(path):
    print("\n" + "="*50)
    print("📦 LOADING SALES DATA")
    print("="*50)

    df = pd.read_csv(path)

    print(f"✅ Rows loaded     : {len(df)}")
    print(f"✅ Columns         : {list(df.columns)}")
    print(f"\n📋 Data Types:")
    print(df.dtypes)
    print(f"\n📊 First 5 Rows:")
    print(df.head())
    print(f"\n⚠️  Missing Values:")
    print(df.isnull().sum())
    print(f"\n📈 Basic Statistics:")
    print(df[['quantity','revenue']].describe())

    return df


# ─────────────────────────────────────────
# FUNCTION 2: Load Reviews Data
# ─────────────────────────────────────────
def load_reviews_data(path):
    print("\n" + "="*50)
    print("💬 LOADING REVIEWS DATA")
    print("="*50)

    with open(path, "r") as f:
        reviews_list = json.load(f)

    df = pd.DataFrame(reviews_list)

    print(f"✅ Reviews loaded  : {len(df)}")
    print(f"✅ Columns         : {list(df.columns)}")
    print(f"\n📋 Data Types:")
    print(df.dtypes)
    print(f"\n📊 First 3 Reviews:")
    print(df.head(3))
    print(f"\n⭐ Rating Distribution:")
    print(df['rating'].value_counts().sort_index())
    print(f"\n🏷️  Products in reviews:")
    print(df['product_name'].unique())

    return df


# ─────────────────────────────────────────
# MAIN EXECUTION
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 SmartRetail 360 — Night 1: Data Ingestion")
    print("=" * 50)

    sales_df = load_sales_data(SALES_PATH)
    reviews_df = load_reviews_data(REVIEWS_PATH)

    print("\n" + "="*50)
    print("✅ NIGHT 1 COMPLETE!")
    print("="*50)
    print(f"  Sales records loaded  : {len(sales_df)}")
    print(f"  Reviews loaded        : {len(reviews_df)}")
    print(f"  Missing in sales      : {sales_df.isnull().sum().sum()}")
    print(f"  Avg review rating     : {reviews_df['rating'].mean():.2f}")
    print("="*50)
    print("\n📌 Next: Night 2 — Data Cleaning + SQLite")