import sqlite3

def initialize_warehouse():
    # This automatically creates 'warehouse.db' in your current folder if it doesn't exist
    conn = sqlite3.connect("warehouse.db")
    cursor = conn.cursor()
    
    print("Connecting to warehouse and creating schema...")
    
    # Enable foreign key support in SQLite (it is turned off by default!)
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # Define our DDL statements
    ddl_statements = [
        """
        CREATE TABLE IF NOT EXISTS dim_products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_sku TEXT UNIQUE NOT NULL,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS dim_customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            city TEXT NOT NULL,
            state TEXT NOT NULL,
            segment TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS dim_dates (
            date_id INTEGER PRIMARY KEY,
            full_date TEXT NOT NULL,
            day INTEGER NOT NULL,
            month INTEGER NOT NULL,
            quarter INTEGER NOT NULL,
            year INTEGER NOT NULL,
            day_of_week TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS fact_sales (
            sales_id INTEGER PRIMARY KEY AUTOINCREMENT,
            date_id INTEGER NOT NULL,
            customer_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity_sold INTEGER NOT NULL,
            total_amount REAL NOT NULL,
            discount_applied REAL NOT NULL,
            FOREIGN KEY (date_id) REFERENCES dim_dates(date_id),
            FOREIGN KEY (customer_id) REFERENCES dim_customers(customer_id),
            FOREIGN KEY (product_id) REFERENCES dim_products(product_id)
        );
        """
    ]
    
    # Execute each table creation statement
    for statement in ddl_statements:
        cursor.execute(statement)
        
    conn.commit()
    conn.close()
    print("Success! 'warehouse.db' initialized with a clean Star Schema.")

if __name__ == "__main__":
    initialize_warehouse()