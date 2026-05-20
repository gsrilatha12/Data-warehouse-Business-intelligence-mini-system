import csv
import json
import random
import os
from datetime import datetime, timedelta

def generate_mock_data():
    print("Generating raw source data files...")
    
    # 1. Setup Master Metadata
    products_pool = [
        {"sku": "PROD001", "name": "M3 MacBook Pro", "category": "Electronics", "price": 1999.00},
        {"sku": "PROD002", "name": "UltraWide 34 Inch Monitor", "category": "Electronics", "price": 450.00},
        {"sku": "PROD003", "name": "Ergonomic Mechanical Keyboard", "category": "Accessories", "price": 120.00},
        {"sku": "PROD004", "name": "Wireless Noise-Canceling Headphones", "category": "Electronics", "price": 350.00},
        {"sku": "PROD005", "name": "Premium Leather Office Chair", "category": "Furniture", "price": 299.00},
        {"sku": "PROD006", "name": "Standing Desk (Motorized)", "category": "Furniture", "price": 499.00},
        {"sku": "PROD007", "name": "USB-C Multi-Port Hub", "category": "Accessories", "price": 59.00}
    ]
    
    customers_pool = [
        {"name": "Alice Johnson", "city": "New York", "state": "NY", "segment": "Retail"},
        {"name": "Bob Smith", "city": "San Francisco", "state": "CA", "segment": "Corporate"},
        {"name": "Charlie Brown", "city": "Chicago", "state": "IL", "segment": "Retail"},
        {"name": "Diana Prince", "city": "Los Angeles", "state": "CA", "segment": "Corporate"},
        {"name": "Evan Wright", "city": "Austin", "state": "TX", "segment": "Retail"},
        {"name": "Fiona Gallagher", "city": "Boston", "state": "MA", "segment": "Retail"},
        {"name": "George Clark", "city": "Seattle", "state": "WA", "segment": "Corporate"}
    ]

    # 2. Save Products Pool to a nested JSON file (Simulating a modern app config/catalog)
    with open("raw_products.json", "w") as json_file:
        json.dump({"catalog": products_pool}, json_file, indent=4)
    print("- Created 'raw_products.json'")

    # 3. Generate Transactions CSV (Simulating flat daily dump from a transactional app)
    # We will generate ~500 transactions leading up to May 2026
    start_date = datetime(2026, 1, 1)
    
    with open("raw_transactions.csv", "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        # Write messy/flat CSV headers
        writer.writerow(["transaction_timestamp", "customer_name", "customer_city", "customer_state", "customer_segment", "product_sku", "quantity"])
        
        for _ in range(500):
            # Pick a random date
            random_days = random.randint(0, 135) # covers roughly Jan to mid-May 2026
            tx_timestamp = start_date + timedelta(days=random_days, hours=random.randint(9, 21), minutes=random.randint(0, 59))
            
            cust = random.choice(customers_pool)
            prod = random.choice(products_pool)
            qty = random.choices([1, 2, 3, 5], weights=[70, 20, 7, 3])[0] # prefer lower quantities
            
            writer.writerow([
                tx_timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                cust["name"],
                cust["city"],
                cust["state"],
                cust["segment"],
                prod["sku"],
                qty
            ])
            
    print("- Created 'raw_transactions.csv' with 500 records.")
    print("Source data preparation complete!")

if __name__ == "__main__":
    generate_mock_data()