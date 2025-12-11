# init_db.py
import sqlite3

def init():
    conn = sqlite3.connect('smartload.db')
    c = conn.cursor()
    c.execute('''
    CREATE TABLE IF NOT EXISTS energy_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device TEXT,
        voltage REAL,
        current REAL,
        power REAL,
        energy REAL,
        timestamp TEXT
    )
    ''')
    conn.commit()
    conn.close()
    print("✅ Database 'smartload.db' initialized with table energy_data.")

if __name__ == "__main__":
    init()
