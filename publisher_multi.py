# publisher_multi.py
import paho.mqtt.client as mqtt
import json
import random
import time
import sys
from datetime import datetime

BROKER = "localhost"
PORT = 1883
TOPIC = "smartload/energy"

if len(sys.argv) >= 2:
    device = sys.argv[1]
else:
    print("Usage: python publisher_multi.py <device_name>")
    print("Example: python publisher_multi.py fridge")
    sys.exit(1)

client = mqtt.Client(client_id=f"pub_{device}")
try:
    client.connect(BROKER, PORT)
except Exception as e:
    print("Could not connect to broker:", e)
    sys.exit(1)

print(f"🔌 Publisher '{device}' connected to {BROKER}:{PORT} and publishing on topic '{TOPIC}'")

while True:
    # توليد قياسات عشوائية مع توزيع منطقي بحسب نوع الجهاز (اختياري)
    # هنا توزيع عام؛ يمكنك تعديل إذا أردت محاكاة أجهزة بعينها
    voltage = round(random.uniform(210, 240), 2)
    current = round(random.uniform(0.05, 2.5), 3)   # أمبير
    power = round(voltage * current, 2)              # واط
    energy = round(power * (1.0/3600.0), 6)          # تقريبي: واط*ثانية->و/س (مبسّط) (مثال صغير)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    payload = {
        "device": device,
        "voltage": voltage,
        "current": current,
        "power": power,
        "energy": energy,
        "timestamp": timestamp
    }

    client.publish(TOPIC, json.dumps(payload))
    print(f"📤 [{device}] Sent: {payload}")
    time.sleep(random.randint(2,5))

