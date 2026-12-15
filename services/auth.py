import bcrypt
from database.connection import get_connection


def login_admin(email, password):
    connection = get_connection()

    if connection is None:
        return False, "Koneksi database gagal.", None

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT user_id, nama, email, password_hash, role
            FROM users
            WHERE email = %s
              AND role = 'admin'
              AND is_active = 1
            LIMIT 1
        """

        cursor.execute(query, (email,))
        admin = cursor.fetchone()

        if admin is None:
            return False, "Email atau password salah.", None

        password_hash = admin["password_hash"]

        if isinstance(password_hash, str):
            password_hash = password_hash.encode("utf-8")

        if not bcrypt.checkpw(password.encode("utf-8"), password_hash):
            return False, "Email atau password salah.", None

        data_admin = {
            "user_id": admin["user_id"],
            "nama": admin["nama"],
            "email": admin["email"],
            "role": admin["role"]
        }

        return True, "Login berhasil.", data_admin

    except Exception as e:
        return False, f"Terjadi kesalahan: {e}", None

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()
