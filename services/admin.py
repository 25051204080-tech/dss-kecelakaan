from database.connection import get_connection


def simpan_keputusan(
    laporan_id,
    admin_id,
    keputusan,
    prioritas_final,
    catatan
):
    connection = get_connection()

    if connection is None:
        return False, "Koneksi database gagal."

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        # Ambil hasil DSS terbaru jika sudah tersedia
        cursor.execute(
            """
            SELECT hasil_id
            FROM hasil_dss
            WHERE laporan_id = %s
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (laporan_id,)
        )

        hasil = cursor.fetchone()
        hasil_id = hasil["hasil_id"] if hasil else None

        # Simpan keputusan admin
        cursor.execute(
            """
            INSERT INTO keputusan_admin (
                laporan_id,
                hasil_id,
                admin_id,
                keputusan,
                prioritas_final,
                catatan
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                laporan_id,
                hasil_id,
                admin_id,
                keputusan,
                prioritas_final,
                catatan or None
            )
        )

        # Sesuaikan status laporan
        if keputusan == "Ditolak":
            status_baru = "Ditolak"
        elif keputusan == "Perlu Pemeriksaan Lanjutan":
            status_baru = "Perlu Perbaikan"
        else:
            status_baru = "Dikonfirmasi"

        cursor.execute(
            """
            UPDATE laporan_kecelakaan
            SET status = %s
            WHERE laporan_id = %s
            """,
            (status_baru, laporan_id)
        )

        connection.commit()
        return True, "Keputusan admin berhasil disimpan."

    except Exception as e:
        connection.rollback()
        return False, f"Gagal menyimpan keputusan: {e}"

    finally:
        if cursor is not None:
            cursor.close()

        if connection.is_connected():
            connection.close()


def simpan_mitigasi(
    keputusan_id,
    tindakan,
    petugas_terkait,
    status_mitigasi,
    waktu_tindakan,
    catatan
):
    connection = get_connection()

    if connection is None:
        return False, "Koneksi database gagal."

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO mitigasi (
                keputusan_id,
                tindakan,
                petugas_terkait,
                status_mitigasi,
                waktu_tindakan,
                catatan
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                keputusan_id,
                tindakan,
                petugas_terkait or None,
                status_mitigasi,
                waktu_tindakan,
                catatan or None
            )
        )

        connection.commit()
        return True, "Tindakan mitigasi berhasil dicatat."

    except Exception as e:
        connection.rollback()
        return False, f"Gagal menyimpan mitigasi: {e}"

    finally:
        if cursor is not None:
            cursor.close()

        if connection.is_connected():
            connection.close()


def ambil_keputusan_terbaru(laporan_id):
    connection = get_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                keputusan_id,
                keputusan,
                prioritas_final,
                catatan,
                created_at
            FROM keputusan_admin
            WHERE laporan_id = %s
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (laporan_id,)
        )

        return cursor.fetchone()

    except Exception:
        return None

    finally:
        if cursor is not None:
            cursor.close()

        if connection.is_connected():
            connection.close()


def ambil_mitigasi(keputusan_id):
    connection = get_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                tindakan,
                petugas_terkait,
                status_mitigasi,
                waktu_tindakan,
                catatan
            FROM mitigasi
            WHERE keputusan_id = %s
            ORDER BY created_at DESC
            """,
            (keputusan_id,)
        )

        return cursor.fetchall()

    except Exception:
        return None

    finally:
        if cursor is not None:
            cursor.close()

        if connection.is_connected():
            connection.close()
