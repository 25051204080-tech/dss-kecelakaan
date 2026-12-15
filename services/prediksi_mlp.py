import joblib
import pandas as pd
import numpy as np
import tensorflow as tf

from pathlib import Path


# Lokasi folder model
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"


# Memuat komponen model
model = tf.keras.models.load_model(
    MODEL_DIR / "rta_mlp_model.keras"
)

preprocessor = joblib.load(
    MODEL_DIR / "rta_preprocessor.joblib"
)

label_encoder = joblib.load(
    MODEL_DIR / "rta_label_encoder.joblib"
)

features = joblib.load(
    MODEL_DIR / "rta_features.joblib"
)


# Pemetaan kategori formulir Indonesia ke dataset
PEMETAAN = {
    "jenis_kecelakaan": {
        "Tabrakan antar dua kendaraan":
            "Vehicle with vehicle collision",
        "Tabrakan dengan benda tepi jalan":
            "Collision with roadside objects",
        "Tabrakan dengan pejalan kaki":
            "Collision with pedestrians"
    },

    "cuaca": {
        "Normal": "Normal",
        "Hujan": "Raining",
        "Hujan berangin": "Raining and Windy",
        "Salju": "Snow"
    },

    "tipe_jalan": {
        "Jalan aspal": "Asphalt roads",
        "Jalan tanah": "Earth roads",
        "Jalan berkerikil": "Gravel roads",
        "Jalan beraspal dengan beberapa kerusakan":
            "Asphalt roads with some distress"
    },

    "kondisi_permukaan_jalan": {
        "Kering": "Dry",
        "Tertutup salju": "Snow",
        "Basah atau lembap": "Wet or damp"
    },

    "pencahayaan": {
        "Gelap dengan lampu jalan menyala":
            "Darkness - lights lit",
        "Gelap dengan lampu jalan mati":
            "Darkness - lights unlit",
        "Gelap tanpa penerangan":
            "Darkness - no lighting",
        "Siang hari": "Daylight"
    }
}


def prediksi_kecelakaan(
    jumlah_kendaraan,
    jenis_kecelakaan,
    cuaca,
    tipe_jalan,
    kondisi_permukaan_jalan,
    pencahayaan
):

    try:
        # Banjir belum tersedia dalam kategori pelatihan
        if kondisi_permukaan_jalan == "Banjir di atas 3 cm":
            return {
                "berhasil": False,
                "pesan": (
                    "Kondisi banjir di atas 3 cm belum "
                    "tersedia dalam kategori data pelatihan. "
                    "Admin perlu melakukan pemeriksaan manual."
                )
            }

        # Menerjemahkan input formulir
        data = {
            "Number_of_vehicles_involved": int(jumlah_kendaraan),

            "Type_of_collision":
                PEMETAAN["jenis_kecelakaan"][jenis_kecelakaan],

            "Weather_conditions":
                PEMETAAN["cuaca"][cuaca],

            "Road_surface_type":
                PEMETAAN["tipe_jalan"][tipe_jalan],

            "Road_surface_conditions":
                PEMETAAN["kondisi_permukaan_jalan"][
                    kondisi_permukaan_jalan
                ],

            "Light_conditions":
                PEMETAAN["pencahayaan"][pencahayaan]
        }

        # Membentuk DataFrame sesuai urutan fitur model
        df = pd.DataFrame([data], columns=features)

        # Preprocessing
        X = preprocessor.transform(df)

        # Prediksi MLP
        probabilitas = model.predict(X, verbose=0)[0]

        indeks = int(np.argmax(probabilitas))

        hasil = label_encoder.inverse_transform(
            [indeks]
        )[0]

        # Probabilitas setiap kelas
        hasil_probabilitas = {
            nama: float(nilai)
            for nama, nilai in zip(
                label_encoder.classes_,
                probabilitas
            )
        }

        return {
            "berhasil": True,
            "prediksi": hasil,
            "probabilitas": hasil_probabilitas
        }

    except Exception as e:
        return {
            "berhasil": False,
            "pesan": str(e)
        }
