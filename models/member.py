from database import get_db


class Member:
    @staticmethod
    def get_all(search=None, page=1, per_page=20):
        db = get_db()
        conditions = []
        params = []

        if search:
            conditions.append("(name LIKE ? OR card_number LIKE ? OR phone LIKE ? OR email LIKE ?)")
            search_param = f"%{search}%"
            params.extend([search_param, search_param, search_param, search_param])

        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""

        count = db.execute(
            f"SELECT COUNT(*) FROM members{where_clause}", params
        ).fetchone()[0]

        offset = (page - 1) * per_page
        rows = db.execute(
            f"SELECT * FROM members{where_clause} ORDER BY registered_at DESC LIMIT ? OFFSET ?",
            params + [per_page, offset]
        ).fetchall()

        return rows, count

    @staticmethod
    def get_by_id(member_id):
        db = get_db()
        return db.execute("SELECT * FROM members WHERE id = ?", (member_id,)).fetchone()

    @staticmethod
    def get_by_card_number(card_number):
        db = get_db()
        return db.execute("SELECT * FROM members WHERE card_number = ?", (card_number,)).fetchone()

    @staticmethod
    def create(card_number, name, gender=None, phone=None, email=None,
               address=None, membership_type='regular', max_borrow_limit=5):
        db = get_db()
        cursor = db.execute(
            """INSERT INTO members (card_number, name, gender, phone, email, address,
               membership_type, max_borrow_limit)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (card_number, name, gender, phone, email, address, membership_type, max_borrow_limit)
        )
        db.commit()
        return cursor.lastrowid

    @staticmethod
    def update(member_id, **kwargs):
        db = get_db()
        allowed = {'card_number', 'name', 'gender', 'phone', 'email',
                   'address', 'membership_type', 'max_borrow_limit', 'is_active'}
        fields = {k: v for k, v in kwargs.items() if k in allowed}
        if not fields:
            return
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values()) + [member_id]
        db.execute(f"UPDATE members SET {set_clause} WHERE id = ?", values)
        db.commit()

    @staticmethod
    def delete(member_id):
        db = get_db()
        db.execute("DELETE FROM members WHERE id = ?", (member_id,))
        db.commit()

    @staticmethod
    def get_active_borrows_count(member_id):
        db = get_db()
        return db.execute(
            "SELECT COUNT(*) FROM borrows WHERE member_id = ? AND status = 'borrowed'",
            (member_id,)
        ).fetchone()[0]

    @staticmethod
    def get_statistics():
        db = get_db()
        total = db.execute("SELECT COUNT(*) FROM members").fetchone()[0]
        active = db.execute("SELECT COUNT(*) FROM members WHERE is_active = 1").fetchone()[0]
        return {'total': total, 'active': active}