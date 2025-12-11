# export_dataset.py
import sqlite3
import pandas as pd
import os

DB = os.path.join(os.path.dirname(__file__), "smartload.db")

def export_csv(csv_name="energy_dataset.csv"):
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM energy_data ORDER BY timestamp", conn)
    conn.close()
    if df.empty:
        print("No rows in DB to export.")
        return
    df.to_csv(csv_name, index=False)
    print(f"✅ Exported {len(df)} rows to '{csv_name}'")

if __name__ == "__main__":
    export_csv()

