from database.connection import get_connection

conn = get_connection()

if conn:
    print("BERHASIL: Streamlit project terhubung ke MySQL!")

    cursor = conn.cursor()
    cursor.execute("SHOW TABLES")

    print("Daftar tabel:")
    for table in cursor.fetchall():
        print(table[0])

    cursor.close()
    conn.close()
else:
    print("GAGAL: Periksa konfigurasi MySQL.")
