import sqlite3
import random
from datetime import datetime, timedelta

def setup_database(db_path="mile.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create tables
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS business_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        department TEXT,
        metric_name TEXT,
        metric_value REAL,
        dimension TEXT -- e.g., 'Retail', 'Corporate'
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS milestones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        discovery_date TEXT,
        law_applied TEXT,
        description TEXT,
        verification_sql TEXT,
        status TEXT -- 'Pending', 'Approved', 'Rejected'
    )
    ''')

    # Seed data
    departments = ["Retail Dept 1", "Retail Dept 2", "Corporate Dept A", "Corporate Dept B", "Digital Banking"]
    metrics = ["Revenue", "New Customers", "NPL Ratio"]
    
    start_date = datetime(2025, 12, 1)
    
    # Normal data simulation
    for i in range(30):
        current_date = (start_date + timedelta(days=i)).strftime('%Y-%m-%d')
        for dept in departments:
            for metric in metrics:
                val = random.uniform(100, 500) if metric != "NPL Ratio" else random.uniform(0.01, 0.05)
                cursor.execute("INSERT INTO business_data (date, department, metric_name, metric_value, dimension) VALUES (?, ?, ?, ?, ?)",
                               (current_date, dept, metric, val, 'Retail' if 'Retail' in dept else 'Corporate'))

    # Insert some "Milestone" triggers
    # 1. Temporal: Record breaking revenue for Digital Banking
    cursor.execute("INSERT INTO business_data (date, department, metric_name, metric_value, dimension) VALUES (?, ?, ?, ?, ?)",
                   ("2026-01-01", "Digital Banking", "Revenue", 2000.0, "Digital"))
    
    # 2. Comparative: Outlier growth for Retail Dept 2
    cursor.execute("INSERT INTO business_data (date, department, metric_name, metric_value, dimension) VALUES (?, ?, ?, ?, ?)",
                   ("2026-01-01", "Retail Dept 2", "New Customers", 500.0, "Retail"))
    
    # 3. Structural: Pareto (Corporate Dept A contributing most)
    cursor.execute("INSERT INTO business_data (date, department, metric_name, metric_value, dimension) VALUES (?, ?, ?, ?, ?)",
                   ("2026-01-01", "Corporate Dept A", "Revenue", 5000.0, "Corporate"))

    conn.commit()
    conn.close()
    print(f"Database {db_path} setup and seeded.")

if __name__ == "__main__":
    setup_database()
