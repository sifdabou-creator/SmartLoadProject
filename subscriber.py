# subscriber.py
import paho.mqtt.client as mqtt
import sqlite3
import json
import os

DB = os.path.join(os.path.dirname(__file__), "smartload.db")
BROKER = "localhost"
PORT = 1883
TOPIC = "smartload/energy"

def init_db():
    conn = sqlite3.connect(DB)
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

def insert_record(data):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''
        INSERT INTO energy_data (device, voltage, current, power, energy, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (data.get('device'), data.get('voltage'), data.get('current'),
          data.get('power'), data.get('energy'), data.get('timestamp')))
    conn.commit()
    conn.close()

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("🔌 Connected to MQTT broker.")
        client.subscribe(TOPIC)
        print(f"📡 Subscribed to topic: {TOPIC}")
    else:
        print("❌ MQTT connect failed with rc:", rc)

def on_message(client, userdata, message):
    try:
        payload = message.payload.decode('utf-8')
        print("📥 Received:", payload)
        data = json.loads(payload)
        insert_record(data)
    except Exception as e:
        print("⚠️ Error processing message:", e)

if __name__ == "__main__":
    init_db()
    client = mqtt.Client(client_id="central_subscriber")
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER, PORT)
    print("Subscriber running, waiting for messages...")
    client.loop_forever()

