import uuid
from database.connection import get_connection


def simpan_laporan(
    nama_pelapor,
    kontak_pelapor,
    alamat_lokasi,
    waktu_kejadian,
    jumlah_kendaraan,
    cuaca,
    tipe_jalan,
    pencahayaan,
    kondisi_permukaan_jalan,
    jenis_kecelakaan,
    deskripsi,
    latitude=None,
    longitude=None
):
    connection = get_connection()

    if connection is None:
        return False, "Koneksi database gagal.", None

    cursor = None

    try:
        cursor = connection.cursor()

        kode_laporan = "KCL-" + uuid.uuid4().hex[:8].upper()

        query = """
            INSERT INTO laporan_kecelakaan (
                kode_laporan,
                user_id,
                nama_pelapor,
                kontak_pelapor,
                alamat_lokasi,
                latitude,
                longitude,
                waktu_kejadian,
                jumlah_kendaraan,
                cuaca,
                tipe_jalan,
                kondisi_pencahayaan,
                kondisi_permukaan_jalan,
                jenis_kecelakaan,
                deskripsi,
                status
            )
            VALUES (
                %s, NULL, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s, %s,
                'Menunggu Pemeriksaan'
            )
        """

        values = (
            kode_laporan,
            nama_pelapor.strip() or None if nama_pelapor else None,
            kontak_pelapor.strip() or None if kontak_pelapor else None,
            alamat_lokasi,
            latitude,
            longitude,
            waktu_kejadian,
            jumlah_kendaraan,
            cuaca,
            tipe_jalan,
            pencahayaan,
            kondisi_permukaan_jalan,
            jenis_kecelakaan,
            deskripsi or None
        )

        cursor.execute(query, values)
        connection.commit()

        return True, "Laporan berhasil dikirim.", kode_laporan

    except Exception as e:
        connection.rollback()
        return False, f"Gagal menyimpan laporan: {e}", None

    finally:
        if cursor is not None:
            cursor.close()

        if connection.is_connected():
            connection.close()
