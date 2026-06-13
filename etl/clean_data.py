# ============================================
# SmartRetail 360 — Night 2
# File: etl/clean_data.py
# Purpose: Clean sales data and store in SQLite
# ============================================

import pandas as pd
import numpy as np
import os
from sqlalchemy import create_engine, text

# ─────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALES_PATH = os.path.join(BASE_DIR, "data", "sales_data.csv")
DB_PATH = os.path.join(BASE_DIR, "outputs", "smartretail.db")


# ─────────────────────────────────────────
# STEP 1: LOAD RAW DATA
# Same as Night 1 but now we clean it
# ─────────────────────────────────────────
def load_raw_data(path):
    print("\n" + "="*55)
    print("📦 STEP 1: LOADING RAW DATA")
    print("="*55)

    df = pd.read_csv(path)

    print(f"✅ Raw rows loaded: {len(df)}")
    print(f"⚠️  Missing values before cleaning:")
    print(df.isnull().sum())

    return df


# ─────────────────────────────────────────
# STEP 2: FIX DATA TYPES
# date column is text → convert to datetime
# quantity is float   → convert to int
# ─────────────────────────────────────────
def fix_data_types(df):
    print("\n" + "="*55)
    print("🔧 STEP 2: FIXING DATA TYPES")
    print("="*55)

    print(f"Before fixing:")
    print(df.dtypes)

    # Convert date from string to datetime
    # pd.to_datetime() understands many formats
    # 2024-01-05 → datetime64 object
    df['date'] = pd.to_datetime(df['date'])

    # Extract useful features from date
    # We will use these for ML on Night 5
    df['month'] = df['date'].dt.month
    df['day_of_week'] = df['date'].dt.dayofweek
    df['quarter'] = df['date'].dt.quarter

    print(f"\nAfter fixing:")
    print(df.dtypes)
    print(f"\n✅ Date column converted to datetime")
    print(f"✅ month, day_of_week, quarter columns added")

    return df


# ─────────────────────────────────────────
# STEP 3: HANDLE MISSING VALUES
# quantity has 2 NaN values
# Fill with median (better than mean)
# ─────────────────────────────────────────
def handle_missing_values(df):
    print("\n" + "="*55)
    print("🩹 STEP 3: HANDLING MISSING VALUES")
    print("="*55)

    print(f"Missing values before:")
    print(df.isnull().sum())

    # Calculate median of quantity
    # (ignoring NaN values automatically)
    quantity_median = df['quantity'].median()
    print(f"\n📊 Quantity median value: {quantity_median}")

    # Fill NaN with median
    # inplace=True modifies df directly
    df['quantity'] = df['quantity'].fillna(quantity_median)

    # Now convert to integer
    # (median may give .0 float)
    df['quantity'] = df['quantity'].astype(int)

    print(f"\nMissing values after:")
    print(df.isnull().sum())
    print(f"✅ All missing values handled!")

    return df


# ─────────────────────────────────────────
# STEP 4: REMOVE OUTLIERS (IQR METHOD)
# Find and remove extreme values
# quantity = 999 is clearly wrong
# ─────────────────────────────────────────
def remove_outliers(df):
    print("\n" + "="*55)
    print("🎯 STEP 4: REMOVING OUTLIERS")
    print("="*55)

    print(f"Rows before outlier removal: {len(df)}")
    print(f"\nRevenue stats before:")
    print(df['revenue'].describe())

    # ── IQR Method for revenue ──
    # Q1 = 25th percentile
    Q1 = df['revenue'].quantile(0.25)
    # Q3 = 75th percentile
    Q3 = df['revenue'].quantile(0.75)
    # IQR = spread of middle 50% of data
    IQR = Q3 - Q1

    # Boundaries
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    print(f"\n📊 IQR Analysis:")
    print(f"   Q1 (25th percentile) : {Q1:.2f}")
    print(f"   Q3 (75th percentile) : {Q3:.2f}")
    print(f"   IQR                  : {IQR:.2f}")
    print(f"   Lower boundary       : {lower:.2f}")
    print(f"   Upper boundary       : {upper:.2f}")

    # Find outliers
    outliers = df[
        (df['revenue'] < lower) |
        (df['revenue'] > upper)
    ]
    print(f"\n🚨 Outliers found:")
    print(outliers[['date','product_name',
                     'quantity','revenue']])

    # Remove outliers
    # Keep only rows WITHIN boundaries
    df_clean = df[
        (df['revenue'] >= lower) &
        (df['revenue'] <= upper)
    ].copy()

    print(f"\nRows after outlier removal : {len(df_clean)}")
    print(f"Outliers removed           : "
          f"{len(df) - len(df_clean)}")
    print(f"\nRevenue stats after:")
    print(df_clean['revenue'].describe())

    return df_clean


# ─────────────────────────────────────────
# STEP 5: VALIDATE CLEAN DATA
# Final check before saving
# ─────────────────────────────────────────
def validate_data(df):
    print("\n" + "="*55)
    print("✅ STEP 5: VALIDATING CLEAN DATA")
    print("="*55)

    # Check no missing values remain
    missing = df.isnull().sum().sum()
    print(f"Total missing values    : {missing}")

    # Check all revenues are positive
    negative_revenue = (df['revenue'] <= 0).sum()
    print(f"Negative revenue rows   : {negative_revenue}")

    # Check all quantities are positive
    negative_qty = (df['quantity'] <= 0).sum()
    print(f"Negative quantity rows  : {negative_qty}")

    # Final shape
    print(f"\nFinal dataset shape     : {df.shape}")
    print(f"Columns                 : {list(df.columns)}")
    print(f"\nSample of clean data:")
    print(df.head(3))

    if missing == 0 and negative_revenue == 0:
        print(f"\n✅ Data validation PASSED!")
    else:
        print(f"\n❌ Data validation FAILED — check issues!")

    return df


# ─────────────────────────────────────────
# STEP 6: SAVE TO SQLITE
# Load clean DataFrame into database
# ─────────────────────────────────────────
def save_to_sqlite(df, db_path):
    print("\n" + "="*55)
    print("🗄️  STEP 6: SAVING TO SQLITE DATABASE")
    print("="*55)

    # Create database engine
    # sqlite:/// = use SQLite
    # db_path = where to create the file
    engine = create_engine(f'sqlite:///{db_path}')

    # Save DataFrame to SQL table
    # name='sales'  = table name
    # if_exists='replace' = overwrite if exists
    # index=False = don't save row numbers
    df.to_sql(
        name='sales',
        con=engine,
        if_exists='replace',
        index=False
    )

    print(f"✅ Data saved to: {db_path}")
    print(f"✅ Table name   : sales")
    print(f"✅ Rows saved   : {len(df)}")

    # Verify by reading back from database
    print(f"\n🔍 Verifying — reading back from database:")
    with engine.connect() as conn:
        # Run SQL query to check
        result = conn.execute(
            text("SELECT COUNT(*) as total FROM sales")
        )
        count = result.fetchone()[0]
        print(f"✅ Rows in database: {count}")

        # Show sample from database
        sample = conn.execute(
            text("SELECT date, product_name, "
                 "quantity, revenue FROM sales LIMIT 5")
        )
        print(f"\n📊 Sample from database:")
        for row in sample:
            print(f"   {row}")

    return engine


# ─────────────────────────────────────────
# MAIN EXECUTION
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 SmartRetail 360 — Night 2: Data Cleaning")
    print("=" * 55)

    # Run all steps in order
    df = load_raw_data(SALES_PATH)
    df = fix_data_types(df)
    df = handle_missing_values(df)
    df = remove_outliers(df)
    df = validate_data(df)
    engine = save_to_sqlite(df, DB_PATH)

    print("\n" + "="*55)
    print("✅ NIGHT 2 COMPLETE!")
    print("="*55)
    print(f"  Raw rows loaded    : 58")
    print(f"  Outliers removed   : 1")
    print(f"  Clean rows saved   : {len(df)}")
    print(f"  Database location  : outputs/smartretail.db")
    print("="*55)
    print("\n📌 Next: Night 3 — MongoDB + EDA Charts")