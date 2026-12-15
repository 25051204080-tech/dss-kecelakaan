ATURAN_KEPUTUSAN = {
    "Fatal injury": {
        "prioritas": "Tinggi",
        "rekomendasi": (
            "Segera menghubungi layanan darurat dan "
            "memprioritaskan pengiriman petugas serta "
            "bantuan medis ke lokasi kejadian."
        ),
        "penanggung_jawab": (
            "Operator pusat kendali, petugas darurat "
            "dan tenaga medis"
        )
    },

    "Serious Injury": {
        "prioritas": "Sedang",
        "rekomendasi": (
            "Menghubungi petugas terkait untuk melakukan "
            "penilaian kondisi di lokasi dan mengoordinasikan "
            "bantuan medis sesuai kebutuhan."
        ),
        "penanggung_jawab": (
            "Operator pusat kendali dan petugas lapangan"
        )
    },

    "Slight Injury": {
        "prioritas": "Rendah",
        "rekomendasi": (
            "Melakukan pemeriksaan awal dan penanganan "
            "sesuai kondisi korban."
        ),
        "penanggung_jawab": (
            "Operator pusat kendali dan petugas lapangan"
        )
    }
}

def ambil_aturan_keputusan(prediksi):
    return ATURAN_KEPUTUSAN.get(prediksi)
