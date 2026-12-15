import json

from database.connection import get_connection
from services.aturan_keputusan import ambil_aturan_keputusan


def simpan_hasil_dss(laporan_id, data_input, hasil_mlp):

    if not hasil_mlp.get("berhasil"):
        return False, "Hasil prediksi tidak tersedia."

    prediksi_asli = hasil_mlp["prediksi"]

    # Menyesuaikan label model dengan ENUM database
    pemetaan_label = {
        "Fatal injury": "Fatal Injury",
        "Serious Injury": "Serious Injury",
        "Slight Injury": "Slight Injury"
    }

    prediksi_db = pemetaan_label.get(prediksi_asli)

    if not prediksi_db:
        return False, "Label prediksi tidak dikenali."

    aturan = ambil_aturan_keputusan(prediksi_asli)

    if not aturan:
        return False, "Aturan keputusan tidak ditemukan."

    probabilitas = hasil_mlp["probabilitas"]

    data_json = json.dumps(
        data_input,
        ensure_ascii=False
    )

    connection = get_connection()

    if connection is None:
        return False, "Koneksi database gagal."

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO hasil_dss (
                laporan_id,
                data_preprocessing,
                prediksi_mlp,
                probabilitas_slight,
                probabilitas_serious,
                probabilitas_fatal,
                prioritas_dss,
                rekomendasi,
                versi_model
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        nilai = (
            int(laporan_id),
            data_json,
            prediksi_db,
            probabilitas.get("Slight Injury"),
            probabilitas.get("Serious Injury"),
            probabilitas.get("Fatal injury"),
            aturan["prioritas"],
            aturan["rekomendasi"],
            "rta_mlp_model_v1"
        )

        cursor.execute(query, nilai)
        connection.commit()

        return True, "Hasil prediksi berhasil disimpan."

    except Exception as e:
        connection.rollback()
        return False, f"Gagal menyimpan hasil DSS: {e}"

    finally:
        if cursor:
            cursor.close()

        connection.close()
