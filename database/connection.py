import os
import mysql.connector
from mysql.connector import Error


def get_connection():
    """
    Railway: gunakan variabel MYSQLHOST, MYSQLPORT, MYSQLUSER,
    MYSQLPASSWORD, MYSQLDATABASE dari service MySQL.
    Lokal: fallback ke konfigurasi XAMPP.
    """
    host = os.getenv("MYSQLHOST", "localhost")
    port = int(os.getenv("MYSQLPORT", "3306"))
    user = os.getenv("MYSQLUSER", "root")
    password = os.getenv("MYSQLPASSWORD", "")
    database = os.getenv("MYSQLDATABASE", "dss_kecelakaan")

    try:
        connection = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            connection_timeout=15,
        )
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Koneksi MySQL gagal: {e}")

    return None
