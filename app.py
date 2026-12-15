import streamlit as st
import pandas as pd
import folium

from streamlit_folium import st_folium
from datetime import datetime
from services.auth import login_admin
from services.laporan import simpan_laporan
from database.connection import get_connection
from services.admin import (
    simpan_keputusan,
    simpan_mitigasi,
    ambil_keputusan_terbaru,
    ambil_mitigasi
)
from services.aturan_keputusan import ambil_aturan_keputusan
from services.prediksi_mlp import prediksi_kecelakaan
from services.hasil_dss import simpan_hasil_dss
from services.verifikasi_prediksi import (
    simpan_verifikasi_prediksi,
    ambil_verifikasi_terakhir,
    ambil_riwayat_verifikasi
)

# Ganti dengan nomor resmi petugas/admin sebelum aplikasi dipublikasikan.
KONTAK_PETUGAS = "6283831129367"

st.set_page_config(
    page_title="DSS Kecelakaan Lalu Lintas",
    page_icon="🚑",
    layout="wide"
)

st.markdown(
    """
    <style>
        [data-testid="stSidebar"] {
            display: none;
        }

        [data-testid="collapsedControl"] {
            display: none;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1200px;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# =========================
# SESSION STATE
# =========================

if "admin" not in st.session_state:
    st.session_state.admin = None

if "halaman" not in st.session_state:
    st.session_state.halaman = "Beranda"


# =========================
# FUNGSI DASHBOARD ADMIN
# =========================

def ambil_laporan():
    connection = get_connection()

    if connection is None:
        return None

    try:
        query = """
            SELECT
                l.laporan_id,
                l.kode_laporan,
                l.nama_pelapor,
                l.kontak_pelapor,
                l.alamat_lokasi,
                l.latitude,
                l.longitude,
                l.waktu_kejadian,
                l.jumlah_kendaraan,
                l.cuaca,
                l.tipe_jalan,
                l.kondisi_pencahayaan,
                l.kondisi_permukaan_jalan,
                l.jenis_kecelakaan,
                l.deskripsi,
                l.status,
                h.prediksi_mlp,
                h.prioritas_dss,
                h.rekomendasi,
                h.probabilitas_slight,
                h.probabilitas_serious,
                h.probabilitas_fatal
            FROM laporan_kecelakaan AS l
            LEFT JOIN hasil_dss AS h
                ON h.hasil_id = (
                    SELECT MAX(h2.hasil_id)
                    FROM hasil_dss AS h2
                    WHERE h2.laporan_id = l.laporan_id
                )
            ORDER BY l.created_at DESC
        """

        return pd.read_sql(query, connection)

    except Exception as e:
        st.error(f"Gagal mengambil data laporan: {e}")
        return None

    finally:
        connection.close()


# =========================
# HALAMAN BERANDA
# =========================



def halaman_beranda():

    # HEADER
    kolom_logo, kolom_admin = st.columns([6, 1])

    with kolom_logo:
        st.markdown("### DSS Kecelakaan")
        st.caption("Traffic Accident Response System")

    with kolom_admin:
        st.write("")
        if st.button("Login Admin", key="akses_admin", width="stretch"):
            st.session_state.halaman = "Login Admin"
            st.rerun()

    st.divider()

    # HERO SECTION
    st.write("")
    st.write("")

    st.markdown(
        "<span style='color:#DC2626; font-weight:bold; "
        "letter-spacing:1px;'>LAYANAN PELAPORAN KECELAKAAN</span>",
        unsafe_allow_html=True
    )

    st.title("Laporkan Kecelakaan Lalu Lintas")

    st.markdown(
        "Sampaikan informasi kejadian kecelakaan agar "
        "laporan dapat segera diperiksa dan ditindaklanjuti "
        "oleh petugas terkait."
    )

    st.write("")

    if st.button(
        "LAPORKAN KECELAKAAN",
        type="primary",
        width="stretch"
    ):
        st.session_state.halaman = "Form Laporan"
        st.rerun()

    st.write("")
    st.divider()

    # CARA PELAPORAN
    st.subheader("Cara Melaporkan Kecelakaan")

    kolom1, kolom2, kolom3 = st.columns(3)

    with kolom1:
        st.markdown("### 01")
        st.write("**Isi Laporan**")
        st.caption("Masukkan informasi dan lokasi kecelakaan.")

    with kolom2:
        st.markdown("### 02")
        st.write("**Kirim Laporan**")
        st.caption("Kirim laporan agar tersimpan dalam sistem.")

    with kolom3:
        st.markdown("### 03")
        st.write("**Pemeriksaan**")
        st.caption("Admin memeriksa laporan untuk tindak lanjut.")


    st.divider()
    st.subheader("Pusat Bantuan dan Contact Person")
    st.write(
        "Hubungi petugas melalui kontak resmi berikut untuk pertanyaan "
        "mengenai laporan atau tindak lanjut kejadian."
    )
    if KONTAK_PETUGAS == "ISI_NOMOR_RESMI_PETUGAS":
        st.info("Kontak petugas belum diatur. Admin harus mengisi nomor resmi pada variabel KONTAK_PETUGAS di app.py.")
    else:
        nomor_tampil = KONTAK_PETUGAS
        nomor_wa = "".join(ch for ch in KONTAK_PETUGAS if ch.isdigit())
        kolom_kontak, kolom_wa = st.columns(2)
        with kolom_kontak:
            st.markdown("**Contact Person Petugas**")
            st.write(nomor_tampil)
        with kolom_wa:
            st.markdown("**WhatsApp Petugas**")
            st.link_button("Hubungi melalui WhatsApp", f"https://wa.me/{nomor_wa}", width="stretch")

    st.divider()
    st.subheader("Cek Status Laporan")
    st.caption("Masukkan kode laporan yang muncul setelah formulir berhasil dikirim.")
    with st.form("form_cek_status", clear_on_submit=False):
        kode_cek = st.text_input("Kode laporan", placeholder="Contoh: KCL-XXXXXXXX")
        cek_status = st.form_submit_button("Periksa Status", width="stretch")
    if cek_status:
        if not kode_cek.strip():
            st.error("Masukkan kode laporan terlebih dahulu.")
        else:
            koneksi = get_connection()
            if koneksi is None:
                st.error("Tidak dapat terhubung ke database.")
            else:
                kursor = None
                try:
                    kursor = koneksi.cursor(dictionary=True)
                    kursor.execute(
                        """SELECT kode_laporan, nama_pelapor, waktu_kejadian, status, created_at
                           FROM laporan_kecelakaan WHERE UPPER(kode_laporan) = UPPER(%s) LIMIT 1""",
                        (kode_cek.strip(),)
                    )
                    hasil_cek = kursor.fetchone()
                    if hasil_cek:
                        st.success("Laporan ditemukan.")
                        st.write(f"**Kode:** {hasil_cek['kode_laporan']}")
                        st.write(f"**Nama pelapor:** {hasil_cek['nama_pelapor']}")
                        st.write(f"**Waktu kejadian:** {hasil_cek['waktu_kejadian']}")
                        st.info(f"**Status saat ini: {hasil_cek['status']}**")
                    else:
                        st.warning("Kode laporan tidak ditemukan. Periksa kembali kode yang dimasukkan.")
                except Exception as e:
                    st.error(f"Gagal memeriksa status laporan: {e}")
                finally:
                    if kursor:
                        kursor.close()
                    koneksi.close()


def tampilkan_peta_lokasi():

    st.subheader("Tentukan Lokasi Kecelakaan")
    st.write(
        "Klik titik pada peta yang menunjukkan lokasi kejadian."
    )

    if "latitude_lokasi" not in st.session_state:
        st.session_state.latitude_lokasi = None

    if "longitude_lokasi" not in st.session_state:
        st.session_state.longitude_lokasi = None

    # Titik awal peta: wilayah Indonesia
    if st.session_state.latitude_lokasi is not None:
        pusat = [
            st.session_state.latitude_lokasi,
            st.session_state.longitude_lokasi
        ]
        zoom = 15
    else:
        pusat = [-2.5, 118.0]
        zoom = 5

    peta = folium.Map(
        location=pusat,
        zoom_start=zoom,
        tiles="OpenStreetMap"
    )

    # Menampilkan pin lokasi yang dipilih
    if st.session_state.latitude_lokasi is not None:
        folium.Marker(
            location=pusat,
            tooltip="Lokasi kecelakaan",
            popup="Titik lokasi yang dipilih",
            icon=folium.Icon(
                color="red",
                icon="info-sign"
            )
        ).add_to(peta)

    hasil_peta = st_folium(
        peta,
        height=400,
        width=700,
        key="peta_lokasi_kecelakaan",
        returned_objects=["last_clicked"]
    )

    # Menyimpan titik yang diklik
    if hasil_peta and hasil_peta.get("last_clicked"):
        titik = hasil_peta["last_clicked"]

        latitude_baru = titik["lat"]
        longitude_baru = titik["lng"]

        if (
            latitude_baru != st.session_state.latitude_lokasi
            or longitude_baru != st.session_state.longitude_lokasi
        ):
            st.session_state.latitude_lokasi = latitude_baru
            st.session_state.longitude_lokasi = longitude_baru
            st.rerun()

    # Menampilkan koordinat pilihan
    if st.session_state.latitude_lokasi is not None:
        st.success("Lokasi berhasil dipilih.")

        st.write(
            f"Latitude: {st.session_state.latitude_lokasi:.6f}"
        )
        st.write(
            f"Longitude: {st.session_state.longitude_lokasi:.6f}"
        )
    else:
        st.info("Belum ada titik lokasi yang dipilih.")

# =========================
# FORM LAPORAN PUBLIK
# =========================

def halaman_form_laporan():
    st.title("Formulir Laporan Kecelakaan")
    st.warning(
        "Nama dan nomor telepon pelapor wajib diisi. "
        "Laporan anonim tidak dapat dikirim."
    )
    tampilkan_peta_lokasi()
    st.divider()

    with st.form("form_laporan", clear_on_submit=True):

        st.subheader("Identitas Pelapor (Wajib)")

        nama = st.text_input("Nama lengkap pelapor *")
        kontak = st.text_input("Nomor telepon aktif *", placeholder="Contoh: 081234567890")

        st.divider()
        st.subheader("Informasi Kejadian")

        alamat = st.text_area(
            "Alamat atau lokasi kecelakaan *",
            placeholder="Masukkan alamat atau patokan lokasi yang jelas"
        )

        tanggal = st.date_input("Tanggal kejadian *")
        jam = st.time_input("Jam kejadian *")
        waktu = datetime.combine(tanggal, jam)

        jumlah = st.number_input(
            "Jumlah kendaraan yang terlibat *",
            min_value=1,
            max_value=100,
            value=1,
            step=1
        )

        jenis = st.selectbox(
            "Jenis Kecelakaan *",
            [
                "Tabrakan antar dua kendaraan",
                "Tabrakan dengan benda tepi jalan",
                "Tabrakan dengan pejalan kaki"
            ]
        )

        cuaca = st.selectbox(
            "Kondisi Cuaca *",
            [
                "Normal",
                "Hujan",
                "Hujan berangin",
                "Salju"
            ]
        )

        tipe_jalan = st.selectbox(
            "Tipe Jalan *",
            [
                "Jalan aspal",
                "Jalan tanah",
                "Jalan berkerikil",
                "Jalan beraspal dengan beberapa kerusakan"
            ]
        )

        pencahayaan = st.selectbox(
            "Kondisi Pencahayaan *",
            [
                "Gelap dengan lampu jalan menyala",
                "Gelap dengan lampu jalan mati",
                "Gelap tanpa penerangan",
                "Siang hari"
            ]
        )

        kondisi_permukaan_jalan = st.selectbox(
            "Kondisi Permukaan Jalan *",
            [
                "Kering",
                "Banjir di atas 3 cm",
                "Tertutup salju",
                "Basah atau lembap"
            ]
        )

        deskripsi = st.text_area(
            "Keterangan tambahan",
            placeholder="Contoh: terdapat korban yang membutuhkan pertolongan."
        )

        setuju = st.checkbox(
            "Saya memastikan informasi yang saya berikan sesuai dengan yang saya ketahui."
        )

        kirim = st.form_submit_button(
            "Kirim Laporan",
            width="stretch"
        )

        if kirim:
            if not nama.strip():
                st.error("Nama pelapor wajib diisi. Laporan anonim tidak dapat dikirim.")

            elif not kontak.strip():
                st.error("Nomor telepon pelapor wajib diisi.")

            elif len("".join(ch for ch in kontak if ch.isdigit())) < 8:
                st.error("Nomor telepon tidak valid. Masukkan minimal 8 digit.")

            elif not alamat.strip():
                st.error("Lokasi kecelakaan wajib diisi.")

            elif not setuju:
                st.error("Silakan centang pernyataan sebelum mengirim.")

            else:
                berhasil, pesan, kode = simpan_laporan(
                    nama,
                    kontak,
                    alamat,
                    waktu,
                    int(jumlah),
                    cuaca,
                    tipe_jalan,
                    pencahayaan,
                    kondisi_permukaan_jalan,
                    jenis,
                    deskripsi,
                    latitude=st.session_state.latitude_lokasi,
                    longitude=st.session_state.longitude_lokasi
                )

                if berhasil:
                    st.success(pesan)
                    st.subheader("Kode Laporan Anda")
                    st.code(kode)
                    st.info(
                        "Simpan kode ini sebagai bukti laporan. "
                        "Laporan telah masuk ke sistem untuk diperiksa admin."
                    )
                else:
                    st.error(pesan)

    if st.button("Kembali ke Beranda"):
        st.session_state.halaman = "Beranda"
        st.rerun()


# =========================
# LOGIN ADMIN
# =========================

def halaman_login_admin():
    st.title("Login Admin")

    with st.form("login_admin"):
        email = st.text_input("Email")
        password = st.text_input(
            "Password",
            type="password"
        )

        masuk = st.form_submit_button(
            "Masuk",
            width="stretch"
        )

        if masuk:
            berhasil, pesan, admin = login_admin(email, password)

            if berhasil:
                st.session_state.admin = admin
                st.session_state.halaman = "Dashboard Admin"
                st.rerun()
            else:
                st.error(pesan)

    if st.button("Kembali ke Beranda"):
        st.session_state.halaman = "Beranda"
        st.rerun()


# =========================
# DASHBOARD ADMIN
# =========================

def halaman_dashboard_admin():
    admin = st.session_state.admin

    # HEADER DASHBOARD
    kolom_judul, kolom_logout = st.columns([5, 1])
    with kolom_judul:
        st.markdown("## DSS Prioritas Penanganan Kecelakaan Lalu Lintas")
        st.caption("Pusat Kendali Lalu Lintas · Layar Operator")
    with kolom_logout:
        st.write("")
        if st.button("Logout", width="stretch"):
            st.session_state.admin = None
            st.session_state.halaman = "Beranda"
            st.rerun()

    st.divider()

    data = ambil_laporan()
    if data is None:
        st.error("Tidak dapat mengambil data dari database.")
        return

    if data.empty:
        st.info("Belum ada laporan kecelakaan yang masuk.")
        return

    # RINGKASAN PRIORITAS
    prioritas = data["prioritas_dss"].fillna("")
    jumlah_tinggi = int((prioritas == "Tinggi").sum())
    jumlah_sedang = int((prioritas == "Sedang").sum())
    jumlah_rendah = int((prioritas == "Rendah").sum())
    status = data["status"].fillna("").astype(str).str.lower()
    menunggu = int(status.str.contains("menunggu|pemeriksaan", regex=True).sum())

    st.markdown("### Ringkasan Laporan")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Prioritas Tinggi", jumlah_tinggi)
    m2.metric("Prioritas Sedang", jumlah_sedang)
    m3.metric("Prioritas Rendah", jumlah_rendah)
    m4.metric("Laporan menunggu pemeriksaan", menunggu)

    st.caption(
        "Jumlah prioritas dihitung dari hasil DSS yang sudah tersimpan. "
        "Laporan yang belum memiliki hasil prediksi belum masuk ke penghitungan prioritas."
    )

    # DAFTAR LAPORAN
    st.markdown("### Daftar Laporan Kecelakaan")

    tabel = data.copy()
    tabel["prediksi_mlp"] = tabel["prediksi_mlp"].fillna("Belum diprediksi")
    tabel["prioritas_dss"] = tabel["prioritas_dss"].fillna("Belum ditentukan")
    tabel_tampil = tabel[
        [
            "kode_laporan",
            "waktu_kejadian",
            "alamat_lokasi",
            "prediksi_mlp",
            "prioritas_dss",
            "status"
        ]
    ].rename(
        columns={
            "kode_laporan": "Kode Laporan",
            "waktu_kejadian": "Waktu",
            "alamat_lokasi": "Lokasi",
            "prediksi_mlp": "Prediksi Keparahan",
            "prioritas_dss": "Prioritas DSS",
            "status": "Status Laporan"
        }
    )
    st.dataframe(
        tabel_tampil,
        width="stretch",
        hide_index=True,
        column_config={
            "Kode Laporan": st.column_config.TextColumn("Kode Laporan", width="small"),
            "Lokasi": st.column_config.TextColumn("Lokasi", width="large"),
            "Prediksi Keparahan": st.column_config.TextColumn("Prediksi Keparahan", width="medium")
        }
    )

    # PILIH LAPORAN UNTUK DITINJAU
    st.markdown("### Tinjau Laporan")
    pilihan = st.selectbox(
        "Pilih kode laporan yang akan diperiksa",
        data["kode_laporan"].tolist(),
        key="pilihan_laporan_admin"
    )
    detail = data[data["kode_laporan"] == pilihan].iloc[0]

    st.divider()
    st.markdown(f"### Detail Laporan · {detail['kode_laporan']}")

    kolom_detail, kolom_peta = st.columns([1, 1], gap="large")

    with kolom_detail:
        st.markdown("**Informasi Pelapor dan Kejadian**")
        st.write("**Nama pelapor:**", detail["nama_pelapor"] or "-")
        st.write("**Kontak:**", detail["kontak_pelapor"] or "-")
        st.write("**Alamat:**", detail["alamat_lokasi"])
        st.write("**Waktu kejadian:**", detail["waktu_kejadian"])
        st.write("**Jumlah kendaraan:**", detail["jumlah_kendaraan"])
        st.write("**Jenis kecelakaan:**", detail["jenis_kecelakaan"])
        st.write("**Cuaca:**", detail["cuaca"])
        st.write("**Tipe jalan:**", detail["tipe_jalan"])
        st.write("**Kondisi pencahayaan:**", detail["kondisi_pencahayaan"])
        st.write("**Kondisi permukaan jalan:**", detail["kondisi_permukaan_jalan"])
        st.write("**Keterangan:**", detail["deskripsi"] or "-")
        st.write("**Status laporan:**", detail["status"])

    with kolom_peta:
        st.markdown("**Lokasi Kecelakaan**")
        latitude = detail["latitude"]
        longitude = detail["longitude"]

        if pd.notna(latitude) and pd.notna(longitude):
            peta_admin = folium.Map(
                location=[float(latitude), float(longitude)],
                zoom_start=16,
                tiles="OpenStreetMap"
            )
            folium.Marker(
                location=[float(latitude), float(longitude)],
                tooltip="Lokasi Kecelakaan",
                popup=str(detail["alamat_lokasi"]),
                icon=folium.Icon(color="red", icon="info-sign")
            ).add_to(peta_admin)

            st_folium(
                peta_admin,
                height=350,
                width=None,
                key=f"peta_admin_{detail['laporan_id']}"
            )
            st.caption(
                f"Koordinat: {float(latitude):.6f}, {float(longitude):.6f}"
            )
        else:
            st.warning(
                "Koordinat lokasi belum tersedia. "
                "Silakan periksa alamat yang diberikan pelapor."
            )

    # HASIL MLP DAN REKOMENDASI DSS
    st.divider()
    st.markdown("### Analisis dan Rekomendasi DSS")

    hasil_mlp = prediksi_kecelakaan(
        jumlah_kendaraan=detail["jumlah_kendaraan"],
        jenis_kecelakaan=detail["jenis_kecelakaan"],
        cuaca=detail["cuaca"],
        tipe_jalan=detail["tipe_jalan"],
        kondisi_permukaan_jalan=detail["kondisi_permukaan_jalan"],
        pencahayaan=detail["kondisi_pencahayaan"]
    )

    kolom_hasil, kolom_rekomendasi = st.columns([1, 1], gap="large")

    if hasil_mlp["berhasil"]:
        prediksi_mlp = hasil_mlp["prediksi"]
        probabilitas = hasil_mlp["probabilitas"]
        aturan = ambil_aturan_keputusan(prediksi_mlp)

        with kolom_hasil:
            st.markdown("**Hasil Klasifikasi MLP**")
            st.success(prediksi_mlp)
            if aturan:
                st.metric("Prioritas rekomendasi DSS", aturan["prioritas"])
            st.markdown("**Probabilitas setiap kelas**")
            for kelas, nilai in probabilitas.items():
                st.write(f"{kelas}: {nilai * 100:.2f}%")
                st.progress(float(nilai))

        with kolom_rekomendasi:
            st.markdown("**Rekomendasi Tindakan**")
            if aturan:
                st.info(aturan["rekomendasi"])
                st.write("**Penanggung jawab:**")
                st.write(aturan["penanggung_jawab"])
            else:
                st.warning("Aturan keputusan untuk hasil prediksi ini belum tersedia.")

        # Faktor ditampilkan sebagai data masukan, bukan kontribusi model.
        st.markdown("**Faktor kejadian yang menjadi masukan model**")
        f1, f2, f3 = st.columns(3)
        f1.info(f"Jenis kecelakaan\n\n{detail['jenis_kecelakaan']}")
        f2.info(f"Cuaca\n\n{detail['cuaca']}")
        f3.info(f"Jumlah kendaraan\n\n{detail['jumlah_kendaraan']}")

        f4, f5, f6 = st.columns(3)
        f4.info(f"Tipe jalan\n\n{detail['tipe_jalan']}")
        f5.info(f"Pencahayaan\n\n{detail['kondisi_pencahayaan']}")
        f6.info(f"Permukaan jalan\n\n{detail['kondisi_permukaan_jalan']}")

        st.caption(
            "Informasi di atas merupakan variabel masukan model, bukan urutan "
            "tingkat pengaruh fitur. Interpretasi kontribusi fitur membutuhkan "
            "metode analisis tersendiri."
        )

        st.markdown("**Penyimpanan Hasil Prediksi**")
        data_input = {
            "jumlah_kendaraan": int(detail["jumlah_kendaraan"]),
            "jenis_kecelakaan": detail["jenis_kecelakaan"],
            "cuaca": detail["cuaca"],
            "tipe_jalan": detail["tipe_jalan"],
            "kondisi_permukaan_jalan": detail["kondisi_permukaan_jalan"],
            "pencahayaan": detail["kondisi_pencahayaan"]
        }

        if st.button(
            "Simpan Hasil Prediksi",
            key=f"simpan_prediksi_{detail['laporan_id']}"
        ):
            berhasil_simpan, pesan_simpan = simpan_hasil_dss(
                detail["laporan_id"],
                data_input,
                hasil_mlp
            )
            if berhasil_simpan:
                st.success(pesan_simpan)
                st.rerun()
            else:
                st.error(pesan_simpan)

    else:
        with kolom_hasil:
            st.warning("Prediksi MLP belum dapat dilakukan.")
            st.write(hasil_mlp["pesan"])
        with kolom_rekomendasi:
            st.info(
                "Admin tetap dapat memeriksa laporan dan menentukan prioritas "
                "secara manual apabila prediksi tidak tersedia."
            )

    # VERIFIKASI HASIL PREDIKSI OLEH ADMIN
    st.divider()
    st.markdown("### Verifikasi Prediksi MLP")
    st.caption(
        "Masukkan tingkat keparahan aktual setelah memperoleh konfirmasi dari "
        "petugas lapangan atau sumber resmi. Jangan mengisi berdasarkan perkiraan."
    )

    verifikasi_terakhir = ambil_verifikasi_terakhir(int(detail["laporan_id"]))
    if verifikasi_terakhir and verifikasi_terakhir.get("error"):
        st.error(
            "Tabel verifikasi belum tersedia. Jalankan file "
            "verifikasi_prediksi.sql melalui phpMyAdmin terlebih dahulu. "
            f"Detail: {verifikasi_terakhir['error']}"
        )
        verifikasi_terakhir = None

    if verifikasi_terakhir:
        prediksi_terverifikasi = verifikasi_terakhir.get(
            "prediksi_mlp_saat_verifikasi"
        )
        aktual_terverifikasi = verifikasi_terakhir.get("keparahan_aktual")
        waktu_verifikasi = verifikasi_terakhir.get("created_at")
        admin_verifikasi = verifikasi_terakhir.get("nama_admin") or "Admin"

        if prediksi_terverifikasi:
            if prediksi_terverifikasi != aktual_terverifikasi:
                st.error(
                    "PREDIKSI TIDAK SESUAI: MLP menghasilkan "
                    f"{prediksi_terverifikasi}, sedangkan hasil verifikasi "
                    f"menunjukkan {aktual_terverifikasi}. Prioritas perlu "
                    "ditinjau oleh admin."
                )
            else:
                st.success(
                    "Hasil prediksi sesuai dengan hasil verifikasi aktual: "
                    f"{aktual_terverifikasi}."
                )
        else:
            st.warning(
                "Verifikasi aktual sudah dicatat, tetapi prediksi MLP tidak "
                "tersedia saat verifikasi sehingga kesesuaian tidak dapat dihitung."
            )

        vv1, vv2, vv3 = st.columns(3)
        vv1.metric("Prediksi saat verifikasi", prediksi_terverifikasi or "Tidak tersedia")
        vv2.metric("Keparahan aktual", aktual_terverifikasi)
        vv3.metric("Diverifikasi oleh", admin_verifikasi)
        st.caption(f"Waktu verifikasi: {waktu_verifikasi}")
        st.write("**Catatan verifikasi:**", verifikasi_terakhir.get("catatan_verifikasi") or "-")

    with st.form(f"form_verifikasi_{detail['laporan_id']}"):
        st.markdown("**Input hasil pemeriksaan aktual**")
        aktual = st.selectbox(
            "Tingkat keparahan berdasarkan hasil pemeriksaan",
            ["Slight Injury", "Serious Injury", "Fatal Injury"],
            index=None,
            placeholder="Pilih hasil pemeriksaan aktual"
        )
        catatan_verifikasi = st.text_area(
            "Sumber konfirmasi dan catatan pemeriksaan *",
            placeholder=(
                "Contoh: Petugas lapangan mengonfirmasi satu korban meninggal "
                "dunia berdasarkan hasil pemeriksaan di lokasi."
            )
        )
        simpan_verifikasi = st.form_submit_button(
            "Simpan Hasil Verifikasi",
            width="stretch"
        )

        if simpan_verifikasi:
            if not aktual:
                st.error("Pilih tingkat keparahan aktual terlebih dahulu.")
            elif not catatan_verifikasi.strip():
                st.error("Catatan dan sumber konfirmasi wajib diisi.")
            else:
                prediksi_snapshot = (
                    hasil_mlp["prediksi"] if hasil_mlp.get("berhasil") else None
                )
                berhasil_verifikasi, pesan_verifikasi = simpan_verifikasi_prediksi(
                    int(detail["laporan_id"]),
                    int(admin["user_id"]),
                    prediksi_snapshot,
                    aktual,
                    catatan_verifikasi
                )
                if berhasil_verifikasi:
                    st.success(pesan_verifikasi)
                    st.rerun()
                else:
                    st.error(pesan_verifikasi)

    riwayat_verifikasi = ambil_riwayat_verifikasi(int(detail["laporan_id"]))
    if riwayat_verifikasi:
        with st.expander("Lihat riwayat verifikasi"):
            st.dataframe(
                pd.DataFrame(riwayat_verifikasi),
                width="stretch",
                hide_index=True
            )

    # KEPUTUSAN AKHIR ADMIN
    st.divider()
    st.markdown("### Penilaian dan Keputusan Operator")
    st.info(
        "Periksa hasil prediksi MLP bersama kondisi laporan. "
        "Rekomendasi sistem bersifat pendukung; keputusan akhir tetap berada "
        "pada admin atau petugas yang berwenang."
    )

    pemetaan_prioritas = {
        "Slight Injury": "Rendah",
        "Serious Injury": "Sedang",
        "Fatal Injury": "Tinggi"
    }
    prioritas_saran = None
    if verifikasi_terakhir and not verifikasi_terakhir.get("error"):
        prioritas_saran = pemetaan_prioritas.get(
            verifikasi_terakhir.get("keparahan_aktual")
        )
    if not prioritas_saran and hasil_mlp.get("berhasil"):
        aturan_prediksi = ambil_aturan_keputusan(hasil_mlp["prediksi"])
        if aturan_prediksi:
            prioritas_saran = aturan_prediksi.get("prioritas")
    daftar_prioritas = ["Tinggi", "Sedang", "Rendah"]
    indeks_prioritas = (
        daftar_prioritas.index(prioritas_saran)
        if prioritas_saran in daftar_prioritas else 0
    )

    with st.form("form_keputusan"):
        keputusan = st.selectbox(
            "Keputusan penanganan",
            [
                "Disetujui",
                "Diubah",
                "Ditolak",
                "Perlu Pemeriksaan Lanjutan"
            ]
        )
        prioritas = st.selectbox(
            "Prioritas akhir",
            daftar_prioritas,
            index=indeks_prioritas,
            help=(
                f"Saran prioritas berdasarkan verifikasi/prediksi: {prioritas_saran}. "
                "Admin tetap harus mempertimbangkan kondisi lapangan."
                if prioritas_saran else "Tentukan prioritas berdasarkan pemeriksaan admin."
            )
        )
        catatan = st.text_area(
            "Catatan pemeriksaan admin",
            placeholder="Tuliskan alasan dan pertimbangan keputusan."
        )
        simpan = st.form_submit_button(
            "Simpan Keputusan",
            width="stretch"
        )

        if simpan:
            if not catatan.strip():
                st.error("Catatan pemeriksaan wajib diisi.")
            else:
                berhasil, pesan = simpan_keputusan(
                    int(detail["laporan_id"]),
                    int(admin["user_id"]),
                    keputusan,
                    prioritas,
                    catatan
                )
                if berhasil:
                    st.success(pesan)
                    st.rerun()
                else:
                    st.error(pesan)

    # KEPUTUSAN TERAKHIR DAN MITIGASI
    keputusan_terakhir = ambil_keputusan_terbaru(
        int(detail["laporan_id"])
    )

    if keputusan_terakhir:
        st.divider()
        st.markdown("### Keputusan Terakhir")
        kd1, kd2, kd3 = st.columns(3)
        kd1.metric("Keputusan", keputusan_terakhir["keputusan"])
        kd2.metric(
            "Prioritas akhir",
            keputusan_terakhir["prioritas_final"] or "-"
        )
        with kd3:
            st.caption("Catatan admin")
            st.write(keputusan_terakhir["catatan"] or "-")

        st.markdown("### Pencatatan Mitigasi")
        with st.form("form_mitigasi"):
            tindakan = st.text_area(
                "Tindakan mitigasi *",
                placeholder="Contoh: koordinasi dengan petugas terkait."
            )
            petugas = st.text_input("Petugas atau instansi terkait")
            status_mitigasi = st.selectbox(
                "Status mitigasi",
                ["Belum Dimulai", "Sedang Berlangsung", "Selesai"]
            )
            tanggal_tindakan = st.date_input("Tanggal tindakan")
            jam_tindakan = st.time_input("Jam tindakan")
            catatan_mitigasi = st.text_area("Catatan mitigasi")

            simpan_tindakan = st.form_submit_button(
                "Simpan Mitigasi",
                width="stretch"
            )

            if simpan_tindakan:
                if not tindakan.strip():
                    st.error("Tindakan mitigasi wajib diisi.")
                else:
                    waktu_tindakan = datetime.combine(
                        tanggal_tindakan,
                        jam_tindakan
                    )
                    berhasil, pesan = simpan_mitigasi(
                        keputusan_terakhir["keputusan_id"],
                        tindakan,
                        petugas,
                        status_mitigasi,
                        waktu_tindakan,
                        catatan_mitigasi
                    )
                    if berhasil:
                        st.success(pesan)
                        st.rerun()
                    else:
                        st.error(pesan)

        daftar_mitigasi = ambil_mitigasi(
            keputusan_terakhir["keputusan_id"]
        )
        st.markdown("### Riwayat Mitigasi")
        if daftar_mitigasi:
            st.dataframe(
                pd.DataFrame(daftar_mitigasi),
                width="stretch",
                hide_index=True
            )
        else:
            st.caption("Belum ada tindakan mitigasi yang dicatat.")



# =========================
# NAVIGASI UTAMA
# =========================

if st.session_state.admin:
    halaman_dashboard_admin()

elif st.session_state.halaman == "Form Laporan":
    halaman_form_laporan()

elif st.session_state.halaman == "Login Admin":
    halaman_login_admin()

else:
    halaman_beranda()
