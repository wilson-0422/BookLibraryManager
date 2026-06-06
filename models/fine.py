from database import get_db
from datetime import datetime


class Fine:
    @staticmethod
    def get_all(status=None, member_id=None, page=1, per_page=20):
        db = get_db()
        conditions = []
        params = []

        if status:
            conditions.append("f.status = ?")
            params.append(status)

        if member_id:
            conditions.append("f.member_id = ?")
            params.append(member_id)

        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""

        count = db.execute(
            f"""SELECT COUNT(*) FROM fines f
                JOIN borrows b ON f.borrow_id = b.id
                JOIN books bk ON b.book_id = bk.id
                JOIN members m ON f.member_id = m.id
                {where_clause}""", params
        ).fetchone()[0]

        offset = (page - 1) * per_page
        rows = db.execute(
            f"""SELECT f.*, bk.title as book_title,
                m.name as member_name, m.card_number as member_card,
                b.borrow_date, b.due_date, b.return_date
                FROM fines f
                JOIN borrows b ON f.borrow_id = b.id
                JOIN books bk ON b.book_id = bk.id
                JOIN members m ON f.member_id = m.id
                {where_clause}
                ORDER BY f.created_at DESC LIMIT ? OFFSET ?""",
            params + [per_page, offset]
        ).fetchall()

        return rows, count

    @staticmethod
    def get_by_id(fine_id):
        db = get_db()
        return db.execute(
            """SELECT f.*, bk.title as book_title,
               m.name as member_name, m.card_number as member_card,
               b.borrow_date, b.due_date, b.return_date
               FROM fines f
               JOIN borrows b ON f.borrow_id = b.id
               JOIN books bk ON b.book_id = bk.id
               JOIN members m ON f.member_id = m.id
               WHERE f.id = ?""", (fine_id,)
        ).fetchone()

    @staticmethod
    def pay(fine_id):
        db = get_db()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        db.execute(
            "UPDATE fines SET status = 'paid', paid_at = ? WHERE id = ? AND status = 'unpaid'",
            (now, fine_id)
        )
        db.commit()

    @staticmethod
    def waive(fine_id):
        db = get_db()
        db.execute(
            "UPDATE fines SET status = 'waived' WHERE id = ? AND status = 'unpaid'",
            (fine_id,)
        )
        db.commit()

    @staticmethod
    def get_member_fines_total(member_id):
        db = get_db()
        row = db.execute(
            "SELECT COALESCE(SUM(amount), 0) as total FROM fines WHERE member_id = ? AND status = 'unpaid'",
            (member_id,)
        ).fetchone()
        return row['total']

    @staticmethod
    def get_statistics():
        db = get_db()
        total_unpaid = db.execute(
            "SELECT COUNT(*) FROM fines WHERE status = 'unpaid'"
        ).fetchone()[0]
        total_amount_unpaid = db.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM fines WHERE status = 'unpaid'"
        ).fetchone()[0]
        total_paid = db.execute(
            "SELECT COUNT(*) FROM fines WHERE status = 'paid'"
        ).fetchone()[0]
        total_amount_paid = db.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM fines WHERE status = 'paid'"
        ).fetchone()[0]
        return {
            'total_unpaid': total_unpaid,
            'total_amount_unpaid': total_amount_unpaid,
            'total_paid': total_paid,
            'total_amount_paid': total_amount_paid
        }