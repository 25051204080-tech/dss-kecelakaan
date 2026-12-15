import bcrypt
from getpass import getpass
from database.connection import get_connection


def buat_admin():
    print("=== PEMBUATAN AKUN ADMIN ===")

    nama = input("Nama admin: ").strip()
    email = input("Email admin: ").strip()
    password = getpass("Password admin: ")
    konfirmasi = getpass("Ulangi password: ")

    if not nama or not email or not password:
        print("Semua data wajib diisi.")
        return

    if password != konfirmasi:
        print("Konfirmasi password tidak cocok.")
        return

    if len(password) < 8:
        print("Password minimal 8 karakter.")
        return

    connection = get_connection()

    if connection is None:
        print("Koneksi database gagal.")
        return

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT user_id FROM users WHERE role = 'admin' LIMIT 1"
        )

        if cursor.fetchone():
            print("Akun admin sudah tersedia. Pembuatan admin baru dibatalkan.")
            return

        password_hash = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        query = """
            INSERT INTO users (
                nama, email, password_hash, role, is_active
            )
            VALUES (%s, %s, %s, 'admin', 1)
        """

        cursor.execute(
            query,
            (nama, email, password_hash)
        )

        connection.commit()
        print("Akun admin berhasil dibuat.")

    except Exception as e:
        connection.rollback()
        print(f"Gagal membuat akun admin: {e}")

    finally:
        if cursor is not None:
            cursor.close()

        if connection.is_connected():
            connection.close()


if __name__ == "__main__":
    buat_admin()
