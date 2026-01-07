import sqlite3
import json

class SchemaAnalyzer:
    def __init__(self, db_path="mile.db"):
        self.db_path = db_path

    def get_schema_summary(self):
        """
        Extracts table names, column details, and sample data to provide context for AI.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 1. Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        tables = [row[0] for row in cursor.fetchall()]
        
        schema_info = {}
        
        for table in tables:
            # 2. Get column info
            cursor.execute(f"PRAGMA table_info({table});")
            columns = []
            for col in cursor.fetchall():
                columns.append({
                    "name": col[1],
                    "type": col[2],
                    "notnull": bool(col[3]),
                    "pk": bool(col[5])
                })
            
            # 3. Get sample values for categorical-like columns
            # We look for columns that might be dimensions or metrics names
            sample_data = {}
            for col in columns:
                if col['type'].upper() in ['TEXT', 'VARCHAR']:
                    cursor.execute(f"SELECT DISTINCT {col['name']} FROM {table} LIMIT 10;")
                    sample_data[col['name']] = [row[0] for row in cursor.fetchall()]
            
            schema_info[table] = {
                "columns": columns,
                "sample_values": sample_data
            }
            
        conn.close()
        return schema_info

if __name__ == "__main__":
    analyzer = SchemaAnalyzer()
    print(json.dumps(analyzer.get_schema_summary(), indent=2, ensure_ascii=False))
