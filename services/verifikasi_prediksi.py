from database.connection import get_connection


def _normalisasi_label(label):
    """Samakan kapitalisasi label TensorFlow dengan ENUM database."""
    if not label:
        return None
    pemetaan = {
        "Fatal injury": "Fatal Injury",
        "Fatal Injury": "Fatal Injury",
        "Serious Injury": "Serious Injury",
        "Slight Injury": "Slight Injury",
    }
    return pemetaan.get(str(label))


def simpan_verifikasi_prediksi(
    laporan_id,
    admin_id,
    prediksi_mlp,
    keparahan_aktual,
    catatan_verifikasi,
):
    prediksi_db = _normalisasi_label(prediksi_mlp)
    aktual_db = _normalisasi_label(keparahan_aktual)

    if keparahan_aktual and not aktual_db:
        return False, "Kategori keparahan aktual tidak dikenali."
    if not aktual_db:
        return False, "Hasil pemeriksaan aktual harus dipilih."
    if not catatan_verifikasi or not catatan_verifikasi.strip():
        return False, "Catatan verifikasi wajib diisi."

    connection = get_connection()
    if connection is None:
        return False, "Koneksi database gagal."

    cursor = None
    try:
        cursor = connection.cursor()

        cursor.execute(
            """SELECT hasil_id
               FROM hasil_dss
               WHERE laporan_id = %s
               ORDER BY hasil_id DESC
               LIMIT 1""",
            (int(laporan_id),),
        )
        row_hasil = cursor.fetchone()
        hasil_id = row_hasil[0] if row_hasil else None

        cursor.execute(
            """INSERT INTO verifikasi_prediksi
               (laporan_id, hasil_id, prediksi_mlp_saat_verifikasi,
                keparahan_aktual, catatan_verifikasi, admin_id)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (
                int(laporan_id),
                hasil_id,
                prediksi_db,
                aktual_db,
                catatan_verifikasi.strip(),
                int(admin_id),
            ),
        )
        connection.commit()
        return True, "Hasil verifikasi berhasil disimpan."

    except Exception as e:
        connection.rollback()
        return False, f"Gagal menyimpan verifikasi: {e}"

    finally:
        if cursor:
            cursor.close()
        connection.close()


def ambil_verifikasi_terakhir(laporan_id):
    connection = get_connection()
    if connection is None:
        return None

    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """SELECT
                    v.verifikasi_id,
                    v.laporan_id,
                    v.hasil_id,
                    v.prediksi_mlp_saat_verifikasi,
                    v.keparahan_aktual,
                    v.catatan_verifikasi,
                    v.created_at,
                    u.nama AS nama_admin
               FROM verifikasi_prediksi AS v
               LEFT JOIN users AS u ON u.user_id = v.admin_id
               WHERE v.laporan_id = %s
               ORDER BY v.verifikasi_id DESC
               LIMIT 1""",
            (int(laporan_id),),
        )
        return cursor.fetchone()

    except Exception as e:
        # Pesan akan ditangani oleh dashboard; biasanya tabel belum dibuat.
        return {"error": str(e)}

    finally:
        if cursor:
            cursor.close()
        connection.close()


def ambil_riwayat_verifikasi(laporan_id):
    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """SELECT
                    v.prediksi_mlp_saat_verifikasi AS prediksi_mlp,
                    v.keparahan_aktual,
                    v.catatan_verifikasi,
                    v.created_at,
                    u.nama AS admin
               FROM verifikasi_prediksi AS v
               LEFT JOIN users AS u ON u.user_id = v.admin_id
               WHERE v.laporan_id = %s
               ORDER BY v.verifikasi_id DESC""",
            (int(laporan_id),),
        )
        return cursor.fetchall()

    except Exception:
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()
