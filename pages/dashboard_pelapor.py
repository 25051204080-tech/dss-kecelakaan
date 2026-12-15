import streamlit as st

st.title("Dashboard Pelapor")

user = st.session_state["user"]

st.subheader(f"Halo, {user['nama']}!")

st.write("Selamat datang di Sistem Pendukung Keputusan")
st.write("Prioritas Penanganan Kecelakaan Lalu Lintas.")

st.info("Silakan buat laporan jika terjadi kecelakaan lalu lintas.")

st.metric("Status Akun", "Pelapor")
