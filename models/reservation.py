from database import get_db
from datetime import datetime, timedelta


class Reservation:
    @staticmethod
    def get_all(status=None, member_id=None, page=1, per_page=20):
        db = get_db()
        conditions = []
        params = []

        if status:
            conditions.append("r.status = ?")
            params.append(status)

        if member_id:
            conditions.append("r.member_id = ?")
            params.append(member_id)

        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""

        count = db.execute(
            f"""SELECT COUNT(*) FROM reservations r
                JOIN books bk ON r.book_id = bk.id
                JOIN members m ON r.member_id = m.id
                {where_clause}""", params
        ).fetchone()[0]

        offset = (page - 1) * per_page
        rows = db.execute(
            f"""SELECT r.*, bk.title as book_title, bk.isbn as book_isbn,
                m.name as member_name, m.card_number as member_card
                FROM reservations r
                JOIN books bk ON r.book_id = bk.id
                JOIN members m ON r.member_id = m.id
                {where_clause}
                ORDER BY r.reserve_date DESC LIMIT ? OFFSET ?""",
            params + [per_page, offset]
        ).fetchall()

        return rows, count

    @staticmethod
    def get_by_id(reservation_id):
        db = get_db()
        return db.execute(
            """SELECT r.*, bk.title as book_title, bk.isbn as book_isbn,
               m.name as member_name, m.card_number as member_card
               FROM reservations r
               JOIN books bk ON r.book_id = bk.id
               JOIN members m ON r.member_id = m.id
               WHERE r.id = ?""", (reservation_id,)
        ).fetchone()

    @staticmethod
    def create(book_id, member_id, expire_days=3):
        db = get_db()
        now = datetime.now()
        expire_date = now + timedelta(days=expire_days)

        existing = db.execute(
            "SELECT * FROM reservations WHERE book_id = ? AND member_id = ? AND status = 'pending'",
            (book_id, member_id)
        ).fetchone()
        if existing:
            return None, f"您已预约过此书，预约状态为：{existing['status']}"

        cursor = db.execute(
            """INSERT INTO reservations (book_id, member_id, reserve_date, expire_date)
               VALUES (?, ?, ?, ?)""",
            (book_id, member_id, now.strftime('%Y-%m-%d %H:%M:%S'),
             expire_date.strftime('%Y-%m-%d %H:%M:%S'))
        )
        db.commit()
        return cursor.lastrowid, None

    @staticmethod
    def cancel(reservation_id):
        db = get_db()
        db.execute(
            "UPDATE reservations SET status = 'cancelled' WHERE id = ? AND status = 'pending'",
            (reservation_id,)
        )
        db.commit()

    @staticmethod
    def fulfill(reservation_id):
        db = get_db()
        db.execute(
            "UPDATE reservations SET status = 'fulfilled' WHERE id = ? AND status = 'pending'",
            (reservation_id,)
        )
        db.commit()

    @staticmethod
    def expire_overdue():
        db = get_db()
        db.execute(
            "UPDATE reservations SET status = 'expired' WHERE status = 'pending' AND expire_date < datetime('now')"
        )
        db.commit()

    @staticmethod
    def get_pending_count(book_id):
        db = get_db()
        return db.execute(
            "SELECT COUNT(*) FROM reservations WHERE book_id = ? AND status = 'pending'",
            (book_id,)
        ).fetchone()[0]

    @staticmethod
    def get_statistics():
        db = get_db()
        total = db.execute("SELECT COUNT(*) FROM reservations").fetchone()[0]
        pending = db.execute("SELECT COUNT(*) FROM reservations WHERE status = 'pending'").fetchone()[0]
        return {'total': total, 'pending': pending}