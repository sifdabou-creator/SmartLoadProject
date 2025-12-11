# train.py
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.neural_network import MLPRegressor
import os

CSV = os.path.join(os.path.dirname(__file__), "energy_dataset.csv")
MODEL_FILE = os.path.join(os.path.dirname(__file__), "energy_model.pkl")
SCALER_FILE = os.path.join(os.path.dirname(__file__), "energy_scaler.pkl")
ENCODER_FILE = os.path.join(os.path.dirname(__file__), "device_encoder.pkl")

def prepare_data(df):
    # تأكد من الأعمدة المطلوبة
    needed = {'device','voltage','current','power','energy','timestamp'}
    if not needed.issubset(set(df.columns)):
        raise ValueError(f"CSV must contain columns: {needed}")

    # تحويل التاريخ/الوقت إلى ميزات زمنية
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['hour'] = df['timestamp'].dt.hour
    df['minute'] = df['timestamp'].dt.minute

    # نحاول التنبؤ بالقيمة التالية للـ power (shift - per device)
    df = df.sort_values(['device','timestamp'])
    df['next_power'] = df.groupby('device')['power'].shift(-1)
    df = df.dropna(subset=['next_power']).reset_index(drop=True)

    # ترميز جهاز كفئة رقمية
    le = LabelEncoder()
    df['device_enc'] = le.fit_transform(df['device'])

    # الميزات والهدف
    X = df[['device_enc','voltage','current','power','energy','hour','minute']]
    y = df['next_power']

    return X, y, le

def train():
    if not os.path.exists(CSV):
        print("CSV not found. Run export_dataset.py first.")
        return

    df = pd.read_csv(CSV)
    if df.empty:
        print("CSV is empty.")
        return

    X, y, encoder = prepare_data(df)

    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    X_train, X_test, y_train, y_test = train_test_split(Xs, y, test_size=0.2, random_state=42)

    # MLPRegressor (ANN) - يمكنك تعديل الطبقات حسب الحاجة
    model = MLPRegressor(hidden_layer_sizes=(64,32), activation='relu', solver='adam', max_iter=1000, random_state=42)
    print("Training ANN model... This may take a moment.")
    model.fit(X_train, y_train)

    score = model.score(X_test, y_test)
    print(f"✅ Trained. R^2 score on test set: {score:.4f}")

    joblib.dump(model, MODEL_FILE)
    joblib.dump(scaler, SCALER_FILE)
    joblib.dump(encoder, ENCODER_FILE)
    print(f"Saved model -> {MODEL_FILE}")
    print(f"Saved scaler -> {SCALER_FILE}")
    print(f"Saved encoder -> {ENCODER_FILE}")

if __name__ == "__main__":
    train()
