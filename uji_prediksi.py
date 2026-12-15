import joblib
import pandas as pd
import numpy as np
import tensorflow as tf

# Memuat seluruh komponen model
model = tf.keras.models.load_model(
    "models/rta_mlp_model.keras"
)

preprocessor = joblib.load(
    "models/rta_preprocessor.joblib"
)

label_encoder = joblib.load(
    "models/rta_label_encoder.joblib"
)

features = joblib.load(
    "models/rta_features.joblib"
)

# Contoh satu data kecelakaan
data = {
    "Number_of_vehicles_involved": 2,
    "Type_of_collision": "Vehicle with vehicle collision",
    "Weather_conditions": "Normal",
    "Road_surface_type": "Asphalt roads",
    "Road_surface_conditions": "Dry",
    "Light_conditions": "Daylight"
}

# Menyesuaikan urutan fitur dengan model
df = pd.DataFrame([data], columns=features)

# Preprocessing
X = preprocessor.transform(df)

# Prediksi
probabilitas = model.predict(X, verbose=0)

indeks_kelas = np.argmax(probabilitas, axis=1)

hasil = label_encoder.inverse_transform(indeks_kelas)

print("\n=== HASIL PREDIKSI MLP ===")
print("Klasifikasi:", hasil[0])

print("\n=== PROBABILITAS SETIAP KELAS ===")

for nama_kelas, nilai in zip(
    label_encoder.classes_,
    probabilitas[0]
):
    print(f"{nama_kelas}: {nilai * 100:.2f}%")
