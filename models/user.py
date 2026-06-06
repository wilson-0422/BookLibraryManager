from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db


class User:
    @staticmethod
    def get_by_id(user_id):
        db = get_db()
        return db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

    @staticmethod
    def get_by_username(username):
        db = get_db()
        return db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()

    @staticmethod
    def create(username, password, role, display_name, email=None):
        db = get_db()
        password_hash = generate_password_hash(password)
        cursor = db.execute(
            "INSERT INTO users (username, password_hash, role, display_name, email) VALUES (?, ?, ?, ?, ?)",
            (username, password_hash, role, display_name, email)
        )
        db.commit()
        return cursor.lastrowid

    @staticmethod
    def verify_password(user, password):
        return check_password_hash(user['password_hash'], password)

    @staticmethod
    def get_all():
        db = get_db()
        return db.execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()

    @staticmethod
    def update(user_id, **kwargs):
        db = get_db()
        allowed = {'display_name', 'email', 'is_active'}
        fields = {k: v for k, v in kwargs.items() if k in allowed}
        if not fields:
            return
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values()) + [user_id]
        db.execute(f"UPDATE users SET {set_clause} WHERE id = ?", values)
        db.commit()

    @staticmethod
    def change_password(user_id, new_password):
        db = get_db()
        password_hash = generate_password_hash(new_password)
        db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (password_hash, user_id))
        db.commit()