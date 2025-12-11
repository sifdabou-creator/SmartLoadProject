# app.py
from flask import Flask, render_template_string
import sqlite3, os, pandas as pd, numpy as np, joblib
from datetime import datetime

app = Flask(__name__)

DB = os.path.join(os.path.dirname(__file__), "smartload.db")
MODEL_FILE = os.path.join(os.path.dirname(__file__), "energy_model.pkl")
SCALER_FILE = os.path.join(os.path.dirname(__file__), "energy_scaler.pkl")
ENCODER_FILE = os.path.join(os.path.dirname(__file__), "device_encoder.pkl")

# تحميل النموذج إذا كان موجودًا
model = None
scaler = None
encoder = None
if os.path.exists(MODEL_FILE) and os.path.exists(SCALER_FILE) and os.path.exists(ENCODER_FILE):
    model = joblib.load(MODEL_FILE)
    scaler = joblib.load(SCALER_FILE)
    encoder = joblib.load(ENCODER_FILE)
    print("Loaded trained model and scaler.")
else:
    print("Model files not found — prediction will be disabled until you run train.py")

def get_latest_per_device(limit_per_device=1):
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM energy_data ORDER BY timestamp DESC", conn)
    conn.close()
    if df.empty:
        return []
    # نأخذ أحدث سجل لكل جهاز
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values(['device','timestamp'], ascending=[True, False])
    res = df.groupby('device').head(limit_per_device).reset_index(drop=True)
    return res.to_dict('records')

@app.route('/')
def index():
    rows = get_latest_per_device()
    results = []
    for r in rows:
        pred = None
        status = "—"
        if model is not None and scaler is not None and encoder is not None:
            try:
                hour = pd.to_datetime(r['timestamp']).hour
                minute = pd.to_datetime(r['timestamp']).minute
                dev_enc = encoder.transform([r['device']])[0]
                X = np.array([[dev_enc, r['voltage'], r['current'], r['power'], r['energy'], hour, minute]])
                Xs = scaler.transform(X)
                pred_val = model.predict(Xs)[0]
                pred = round(float(pred_val), 2)
                # حالة بسيطة: إذا التوقع أعلى من عتبة -> تنبيه
                status = "High" if pred > (r['power'] * 1.2) else "Normal"
            except Exception as e:
                pred = f"Err: {e}"
                status = "Err"
        results.append({
            'device': r['device'],
            'voltage': r['voltage'],
            'current': r['current'],
            'power': r['power'],
            'energy': r['energy'],
            'timestamp': r['timestamp'],
            'pred_next_power': pred,
            'status': status
        })

    html = """
    <!doctype html>
    <html>
      <head>
        <meta charset="utf-8">
        <title>SmartLoad Dashboard</title>
        <meta http-equiv="refresh" content="5">
        <style>
          body{font-family:Arial; background:#f5f7fb; padding:20px}
          .card{background:white; padding:12px; margin:10px auto; width:820px; border-radius:8px; box-shadow:0 3px 10px rgba(0,0,0,0.08)}
          .row{display:flex; justify-content:space-between; padding:6px 0}
          .title{font-size:18px; font-weight:700}
        </style>
      </head>
      <body>
        <h1>🔋 SmartLoad - Energy Dashboard</h1>
        {% if results|length == 0 %}
          <div class="card">No data yet. Run publisher(s) and subscriber.</div>
        {% endif %}
        {% for r in results %}
          <div class="card">
            <div class="row"><div class="title">{{r.device}}</div><div style="color:{{ 'red' if r.status=='High' else 'green' }}">{{r.status}}</div></div>
            <div class="row"><div>Voltage: {{r.voltage}} V</div><div>Current: {{r.current}} A</div><div>Power: {{r.power}} W</div></div>
            <div class="row"><div>Energy: {{r.energy}} Wh</div><div>Last: {{r.timestamp}}</div><div>Pred next power: <b>{{r.pred_next_power}}</b> W</div></div>
          </div>
        {% endfor %}
      </body>
    </html>
    """
    return render_template_string(html, results=results)

if __name__ == "__main__":
    app.run(debug=True)
