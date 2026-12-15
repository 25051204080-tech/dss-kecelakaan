from services.prediksi_mlp import prediksi_kecelakaan

hasil = prediksi_kecelakaan(
    jumlah_kendaraan=2,
    jenis_kecelakaan="Tabrakan antar dua kendaraan",
    cuaca="Normal",
    tipe_jalan="Jalan aspal",
    kondisi_permukaan_jalan="Kering",
    pencahayaan="Siang hari"
)

print(hasil)
