"""Autentikasi sederhana SIMPOS menggunakan username dan password."""
from db import get_connection


def authenticate(username, password):
    """Cari akun aktif dengan username dan password yang cocok."""
    with get_connection() as conn:
        user = conn.execute(
            """SELECT id_pengguna, nama_pengguna, username, role, status
               FROM pengguna
               WHERE username = %s AND password = %s AND status = TRUE""",
            (username.strip(), password),
        ).fetchone()

    if user is None:
        return None

    return {
        "id_pengguna": user["id_pengguna"],
        "nama_pengguna": user["nama_pengguna"],
        "username": user["username"],
        "role": user["role"],
    }


def create_user(name, username, password, role="Orang Lapangan"):
    """Menambahkan akun pengguna baru."""
    if role not in ("Admin", "Orang Lapangan"):
        raise ValueError("Role tidak valid.")
    if not name.strip() or not username.strip() or not password:
        raise ValueError("Nama, username, dan password wajib diisi.")

    with get_connection() as conn:
        row = conn.execute(
            """INSERT INTO pengguna (nama_pengguna, username, password, role)
               VALUES (%s, %s, %s, %s)
               RETURNING id_pengguna""",
            (name.strip(), username.strip(), password, role),
        ).fetchone()
        return row["id_pengguna"]


def list_users():
    with get_connection() as conn:
        return conn.execute(
            """SELECT id_pengguna, nama_pengguna, username, role, status
               FROM pengguna ORDER BY id_pengguna"""
        ).fetchall()


def set_user_status(user_id, active, current_user_id=None):
    if current_user_id is not None and user_id == current_user_id and not active:
        raise ValueError("Admin tidak dapat menonaktifkan akunnya sendiri.")
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE pengguna SET status = %s WHERE id_pengguna = %s",
            (active, user_id),
        )
        return cursor.rowcount > 0
