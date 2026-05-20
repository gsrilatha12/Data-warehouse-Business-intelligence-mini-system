import sqlite3
import pandas as pd

DB_FILE = "warehouse.db"

def run_analytical_reporting():
    conn = sqlite3.connect(DB_FILE)
    print("Executing Advanced Business Intelligence Queries...\n")
    print("=" * 70)

    # -------------------------------------------------------------------------
    # QUERY 1: Product Performance Analysis
    # -------------------------------------------------------------------------
    print("\nREPORT 1: Top Performing Product Categories & Items")
    print("-" * 70)
    
    query_products = """
    SELECT 
        p.category AS product_category,
        p.product_name,
        SUM(f.quantity_sold) AS total_units_sold,
        ROUND(SUM(f.total_amount), 2) AS total_revenue,
        ROUND(SUM(f.discount_applied), 2) AS total_discounts_given
    FROM fact_sales f
    JOIN dim_products p ON f.product_id = p.product_id
    GROUP BY p.category, p.product_name
    ORDER BY total_revenue DESC;
    """
    df_products = pd.read_sql_query(query_products, conn)
    print(df_products.to_string(index=False))

    # -------------------------------------------------------------------------
    # QUERY 2: Time-Series Quarter-Over-Quarter Growth (Using Window Functions)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("REPORT 2: Chronological Quarter-Over-Quarter Revenue Trends")
    print("-" * 70)
    
    query_quarters = """
    WITH quarterly_sales AS (
        SELECT 
            d.year,
            d.quarter,
            ROUND(SUM(f.total_amount), 2) AS current_quarter_revenue,
            SUM(f.quantity_sold) AS total_items_sold
        FROM fact_sales f
        JOIN dim_dates d ON f.date_id = d.date_id
        GROUP BY d.year, d.quarter
    )
    SELECT 
        year,
        'Q' || quarter AS business_quarter,
        current_quarter_revenue,
        total_items_sold,
        -- Use the LAG window function to pull revenue from the previous sequential row
        LAG(current_quarter_revenue, 1) OVER (ORDER BY year, quarter) AS previous_quarter_revenue,
        ROUND(
            ((current_quarter_revenue - LAG(current_quarter_revenue, 1) OVER (ORDER BY year, quarter)) 
            / LAG(current_quarter_revenue, 1) OVER (ORDER BY year, quarter)) * 100, 2
        ) AS QoQ_growth_percentage
    FROM quarterly_sales;
    """
    df_quarters = pd.read_sql_query(query_quarters, conn)
    print(df_quarters.to_string(index=False))

    # -------------------------------------------------------------------------
    # QUERY 3: Customer Demographic Segment Cohorts
    # -------------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("REPORT 3: Strategic Customer Cohort Behavioral Analysis")
    print("-" * 70)
    
    query_cohorts = """
    SELECT 
        c.segment AS customer_segment,
        c.state AS regional_state,
        COUNT(DISTINCT f.customer_id) AS unique_active_customers,
        COUNT(f.sales_id) AS total_orders_placed,
        ROUND(SUM(f.total_amount), 2) AS aggregate_revenue,
        ROUND(SUM(f.total_amount) / COUNT(DISTINCT f.customer_id), 2) AS average_customer_lifetime_value
    FROM fact_sales f
    JOIN dim_customers c ON f.customer_id = c.customer_id
    GROUP BY c.segment, c.state
    ORDER BY aggregate_revenue DESC, average_customer_lifetime_value DESC;
    """
    df_cohorts = pd.read_sql_query(query_cohorts, conn)
    print(df_cohorts.to_string(index=False))

    conn.close()
    print("\n" + "=" * 70)
    print("🎉 Analytical engine queries compiled successfully!")

if __name__ == "__main__":
    run_analytical_reporting()