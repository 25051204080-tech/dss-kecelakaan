import streamlit as st

st.title("Dashboard Admin")

user = st.session_state["user"]

st.subheader(f"Selamat datang, {user['nama']}!")

st.write("Panel pengelolaan laporan kecelakaan.")

st.metric("Status Akun", "Administrator")
