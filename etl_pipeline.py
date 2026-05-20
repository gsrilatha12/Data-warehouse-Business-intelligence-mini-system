import sqlite3
import json
import pandas as pd
from datetime import datetime

DB_FILE = "warehouse.db"

def run_etl():
    print("Starting ETL Pipeline Process...")
    
    # ==========================================
    # 1. EXTRACT STAGE
    # ==========================================
    print("\n[1/3] Extracting raw files...")
    
    # Extract flat transaction log
    df_raw_tx = pd.read_csv("raw_transactions.csv")
    
    # Extract nested JSON product catalog
    with open("raw_products.json", "r") as f:
        product_catalog = json.load(f)
    df_raw_prod = pd.DataFrame(product_catalog["catalog"])
    
    print(f" Loaded {len(df_raw_tx)} raw transactions and {len(df_raw_prod)} product profiles.")

    # ==========================================
    # 2. TRANSFORM STAGE
    # ==========================================
    print("\n[2/3] Transforming data and building dimensions...")
    
    # --- A. Build dim_products ---
    # Rename column matching our DDL schema mapping
    df_dim_products = df_raw_prod.rename(columns={"sku": "product_sku", "name": "product_name"})
    # Let SQLite handle auto-incrementing the primary key by passing the data without explicit product_id
    
    # --- B. Build dim_customers ---
    # Extract unique customers based on names and locations to avoid duplicates
    df_unique_cust = df_raw_tx[["customer_name", "customer_city", "customer_state", "customer_segment"]].drop_duplicates().reset_index(drop=True)
    df_dim_customers = df_unique_cust.rename(columns={
        "customer_city": "city",
        "customer_state": "state",
        "customer_segment": "segment"
    })
    
    # --- C. Build dim_dates ---
    # Convert string timestamps to actual datetime objects
    df_raw_tx["timestamp_parsed"] = pd.to_datetime(df_raw_tx["transaction_timestamp"])
    
    # Extract unique dates to populate the date dimension lookup
    unique_dates = df_raw_tx["timestamp_parsed"].dt.normalize().drop_duplicates().sort_values()
    
    dates_records = []
    for date_val in unique_dates:
        dates_records.append({
            "date_id": int(date_val.strftime("%Y%m%d")), # ID format: 20260520
            "full_date": date_val.strftime("%Y-%m-%d"),
            "day": date_val.day,
            "month": date_val.month,
            "quarter": (date_val.month - 1) // 3 + 1,
            "year": date_val.year,
            "day_of_week": date_val.strftime("%A")
        })
    df_dim_dates = pd.DataFrame(dates_records)

    # --- D. Build fact_sales (The Matrix Mapping) ---
    print(" Mapping business facts and mapping surrogate keys...")
    
    # Connect to a temporary in-memory database to match the auto-generated IDs, 
    # or handle the index matching directly in Pandas. Let's map it safely via Pandas indexes.
    df_dim_products["product_id"] = df_dim_products.index + 1
    df_dim_customers["customer_id"] = df_dim_customers.index + 1
    
    # Merge transactional log with our newly generated dimension mappings
    df_fact = df_raw_tx.merge(df_dim_products, left_on="product_sku", right_on="product_sku", how="left")
    df_fact = df_fact.merge(df_dim_customers, left_on=["customer_name", "customer_city"], right_on=["customer_name", "city"], how="left")
    
    # Map explicit integer date_ids
    df_fact["date_id"] = df_fact["timestamp_parsed"].dt.strftime("%Y%m%d").astype(int)
    
    # Calculate analytical financial metrics
    df_fact["quantity_sold"] = df_fact["quantity"]
    df_fact["gross_amount"] = df_fact["quantity_sold"] * df_fact["price"]
    
    # Add a data transform rule: Apply 10% discount if quantity sold is greater than 2 items
    df_fact["discount_applied"] = df_fact.apply(lambda row: round(row["gross_amount"] * 0.10, 2) if row["quantity_sold"] > 2 else 0.0, axis=1)
    df_fact["total_amount"] = df_fact["gross_amount"] - df_fact["discount_applied"]
    
    # Isolate only the exact structural columns needed for the fact table DDL
    df_fact_sales = df_fact[["date_id", "customer_id", "product_id", "quantity_sold", "total_amount", "discount_applied"]]

    # ==========================================
    # 3. LOAD STAGE
    # ==========================================
    print("\n[3/3] Loading data frames into SQLite warehouse...")
    conn = sqlite3.connect(DB_FILE)
    
    try:
        # Clear out existing data if any to ensure clean idempotent runs
        cursor = conn.cursor()
        cursor.execute("PRAGMA foreign_keys = OFF;")
        cursor.execute("DELETE FROM fact_sales;")
        cursor.execute("DELETE FROM dim_products;")
        cursor.execute("DELETE FROM dim_customers;")
        cursor.execute("DELETE FROM dim_dates;")
        conn.commit()
        
        # Write dimensions (Note: product_id and customer_id are pushed directly now)
        df_dim_products[["product_id", "product_sku", "product_name", "category", "price"]].to_sql("dim_products", conn, if_exists="append", index=False)
        df_dim_customers[["customer_id", "customer_name", "city", "state", "segment"]].to_sql("dim_customers", conn, if_exists="append", index=False)
        df_dim_dates.to_sql("dim_dates", conn, if_exists="append", index=False)
        
        # Write centralized fact table
        df_fact_sales.to_sql("fact_sales", conn, if_exists="append", index=False)
        
        print("🎉 Database successfully hydrated!")
        print(f" -> Loaded {len(df_dim_products)} rows into dim_products")
        print(f" -> Loaded {len(df_dim_customers)} rows into dim_customers")
        print(f" -> Loaded {len(df_dim_dates)} rows into dim_dates")
        print(f" -> Loaded {len(df_fact_sales)} rows into fact_sales")
        
    except Exception as e:
        print(f"Error during loading database: {str(e)}")
    finally:
        conn.close()

if __name__ == "__main__":
    run_etl()