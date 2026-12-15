import tensorflow as tf
import joblib

print("TensorFlow:", tf.__version__)

try:
    model = tf.keras.models.load_model(
        "models/rta_mlp_model.keras"
    )

    print("\nModel MLP berhasil dimuat!")
    print("\nArsitektur model:")
    model.summary()

    print("\nBentuk input:", model.input_shape)
    print("Bentuk output:", model.output_shape)

    features = joblib.load("models/rta_features.joblib")
    label_encoder = joblib.load("models/rta_label_encoder.joblib")

    print("\nJumlah fitur:", len(features))
    print("Urutan fitur:", features)
    print("Kelas target:", label_encoder.classes_)

except Exception as e:
    print("\nGagal memuat model:")
    print(type(e).__name__, e)
