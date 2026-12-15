import joblib

preprocessor = joblib.load("models/rta_preprocessor.joblib")
features = joblib.load("models/rta_features.joblib")
label_encoder = joblib.load("models/rta_label_encoder.joblib")

print("\n=== URUTAN FITUR MODEL ===")
print(features)

print("\n=== STRUKTUR PREPROCESSOR ===")
print(preprocessor)

print("\n=== LABEL TARGET ===")
print(label_encoder.classes_)

print("\n=== KATEGORI FITUR KATEGORIKAL ===")

encoder = preprocessor.named_transformers_["cat"].named_steps["onehot"]

for nama_fitur, kategori in zip(
    ["Jenis Tabrakan", "Cuaca", "Tipe Jalan",
     "Kondisi Permukaan Jalan", "Pencahayaan"],
    encoder.categories_
):
    print(f"\n{nama_fitur}:")
    print(list(kategori))
