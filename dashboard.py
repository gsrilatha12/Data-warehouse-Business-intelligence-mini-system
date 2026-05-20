import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px

DB_FILE = r"C:\Users\srila\Data_warrehouse\warehouse.db"

# 1. Page Configuration Setup
st.set_page_config(
    page_title="Data Warehouse BI Dashboard",
    page_icon="📊",
    layout="wide"
)

def get_connection():
    return sqlite3.connect(DB_FILE)

# 2. Main Dashboard Title
st.title("📊 Enterprise Sales Business Intelligence Dashboard")
st.markdown("Direct analytical reporting interface connected to our SQLite Star Schema warehouse.")
st.divider() # Corrected from st.hr()

try:
    conn = get_connection()

    # 3. KPI Metrics Ingestion
    kpi_query = """
    SELECT 
        COUNT(sales_id) as total_orders,
        ROUND(SUM(total_amount), 2) as total_revenue,
        SUM(quantity_sold) as total_items,
        ROUND(SUM(discount_applied), 2) as total_discounts
    FROM fact_sales;
    """
    df_kpi = pd.read_sql_query(kpi_query, conn)

    # Render metrics cleanly into four distinct columns
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(label="Total Revenue", value=f"${df_kpi['total_revenue'][0]:,}")
    with col2:
        st.metric(label="Orders Processed", value=f"{df_kpi['total_orders'][0]:,}")
    with col3:
        st.metric(label="Items Units Sold", value=f"{df_kpi['total_items'][0]:,}")
    with col4:
        st.metric(label="Discounts Given", value=f"${df_kpi['total_discounts'][0]:,}")

    st.write("") # Corrected from st.br()

    # 4. Interactive Dropdown Filter Sidebar
    st.sidebar.header("🎯 Dashboard Filter Panel")
    categories = pd.read_sql_query("SELECT DISTINCT category FROM dim_products", conn)["category"].tolist()
    selected_category = st.sidebar.selectbox("Filter by Product Category:", ["All Categories"] + categories)

    # 5. Product Performance Distribution Chart
    st.subheader("📈 Product Revenue & Sales Distributions")
    
    if selected_category == "All Categories":
        prod_query = """
        SELECT p.product_name, SUM(f.total_amount) as revenue
        FROM fact_sales f JOIN dim_products p ON f.product_id = p.product_id
        GROUP BY p.product_name ORDER BY revenue DESC;
        """
    else:
        prod_query = f"""
        SELECT p.product_name, SUM(f.total_amount) as revenue
        FROM fact_sales f JOIN dim_products p ON f.product_id = p.product_id
        WHERE p.category = '{selected_category}'
        GROUP BY p.product_name ORDER BY revenue DESC;
        """
    df_prod_perf = pd.read_sql_query(prod_query, conn)
    
    fig_prod = px.bar(df_prod_perf, x="product_name", y="revenue", 
                      labels={"product_name": "Product Name", "revenue": "Revenue ($)"},
                      template="plotly_white", color="revenue")
    st.plotly_chart(fig_prod, use_container_width=True)

    st.divider() # Corrected from st.hr()

    # 6. Mid-Section Split Layout (Time series and Demographics)
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("⏳ Quarter-Over-Quarter (QoQ) Revenue Growth")
        query_quarters = """
        WITH quarterly_sales AS (
            SELECT d.year, d.quarter, SUM(f.total_amount) AS revenue
            FROM fact_sales f JOIN dim_dates d ON f.date_id = d.date_id
            GROUP BY d.year, d.quarter
            ORDER BY d.year, d.quarter
        )
        SELECT 'Q' || quarter || ' (' || year || ')' AS dynamic_quarter, ROUND(revenue, 2) as revenue 
        FROM quarterly_sales;
        """
        df_qoq = pd.read_sql_query(query_quarters, conn)
        fig_qoq = px.line(df_qoq, x="dynamic_quarter", y="revenue", markers=True,
                          labels={"dynamic_quarter": "Business Quarter", "revenue": "Revenue ($)"},
                          template="plotly_white")
        st.plotly_chart(fig_qoq, use_container_width=True)

    with col_right:
        st.subheader("👥 Customer Segments Distribution")
        query_segments = """
        SELECT c.segment, ROUND(SUM(f.total_amount), 2) as revenue
        FROM fact_sales f JOIN dim_customers c ON f.customer_id = c.customer_id
        GROUP BY c.segment;
        """
        df_segments = pd.read_sql_query(query_segments, conn)
        fig_seg = px.pie(df_segments, values="revenue", names="segment", template="plotly_white")
        st.plotly_chart(fig_seg, use_container_width=True)

    st.divider() # Corrected from st.hr()

    # 7. Low-Level Relational Audit Log Ledger View
    st.subheader("🔍 Grain-Level Fact Table Audit Log")
    with st.expander("Expand to view raw relational data ledger records"):
        query_raw_ledger = """
        SELECT f.sales_id, d.full_date, c.customer_name, p.product_name, f.quantity_sold, f.total_amount
        FROM fact_sales f
        JOIN dim_dates d ON f.date_id = d.date_id
        JOIN dim_customers c ON f.customer_id = c.customer_id
        JOIN dim_products p ON f.product_id = p.product_id
        LIMIT 50;
        """
        df_ledger = pd.read_sql_query(query_raw_ledger, conn)
        st.dataframe(df_ledger, use_container_width=True)

    conn.close()

except Exception as e:
    st.error(f"❌ Dashboard logic error: {e}")