from database import get_db
from datetime import datetime, timedelta


class Borrow:
    @staticmethod
    def get_all(status=None, member_id=None, page=1, per_page=20):
        db = get_db()
        conditions = []
        params = []

        if status:
            conditions.append("b.status = ?")
            params.append(status)

        if member_id:
            conditions.append("b.member_id = ?")
            params.append(member_id)

        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""

        count = db.execute(
            f"""SELECT COUNT(*) FROM borrows b
                JOIN books bk ON b.book_id = bk.id
                JOIN members m ON b.member_id = m.id
                {where_clause}""", params
        ).fetchone()[0]

        offset = (page - 1) * per_page
        rows = db.execute(
            f"""SELECT b.*, bk.title as book_title, bk.isbn as book_isbn,
                m.name as member_name, m.card_number as member_card
                FROM borrows b
                JOIN books bk ON b.book_id = bk.id
                JOIN members m ON b.member_id = m.id
                {where_clause}
                ORDER BY b.borrow_date DESC LIMIT ? OFFSET ?""",
            params + [per_page, offset]
        ).fetchall()

        return rows, count

    @staticmethod
    def get_by_id(borrow_id):
        db = get_db()
        return db.execute(
            """SELECT b.*, bk.title as book_title, bk.isbn as book_isbn,
               m.name as member_name, m.card_number as member_card
               FROM borrows b
               JOIN books bk ON b.book_id = bk.id
               JOIN members m ON b.member_id = m.id
               WHERE b.id = ?""", (borrow_id,)
        ).fetchone()

    @staticmethod
    def create(book_id, member_id, created_by, borrow_duration_days=30):
        db = get_db()
        now = datetime.now()
        due_date = now + timedelta(days=borrow_duration_days)

        cursor = db.execute(
            """INSERT INTO borrows (book_id, member_id, borrow_date, due_date, created_by)
               VALUES (?, ?, ?, ?, ?)""",
            (book_id, member_id, now.strftime('%Y-%m-%d %H:%M:%S'),
             due_date.strftime('%Y-%m-%d %H:%M:%S'), created_by)
        )

        db.execute(
            "UPDATE books SET available_copies = available_copies - 1 WHERE id = ? AND available_copies > 0",
            (book_id,)
        )

        book = db.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        if book['available_copies'] <= 0:
            db.execute("UPDATE books SET status = 'unavailable' WHERE id = ?", (book_id,))

        db.commit()
        return cursor.lastrowid

    @staticmethod
    def return_book(borrow_id):
        db = get_db()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        borrow = db.execute("SELECT * FROM borrows WHERE id = ?", (borrow_id,)).fetchone()
        if not borrow or borrow['status'] != 'borrowed':
            return False, "借阅记录无效或已归还"

        db.execute(
            "UPDATE borrows SET return_date = ?, status = 'returned' WHERE id = ?",
            (now, borrow_id)
        )

        db.execute(
            "UPDATE books SET available_copies = available_copies + 1 WHERE id = ?",
            (borrow['book_id'],)
        )
        db.execute(
            "UPDATE books SET status = 'available' WHERE id = ? AND available_copies > 0",
            (borrow['book_id'],)
        )

        due_date = datetime.strptime(borrow['due_date'], '%Y-%m-%d %H:%M:%S')
        return_time = datetime.now()
        if return_time > due_date:
            overdue_days = (return_time - due_date).days + 1
            fine_per_day = 0.5
            amount = round(overdue_days * fine_per_day, 2)
            db.execute(
                """INSERT INTO fines (borrow_id, member_id, amount, reason)
                   VALUES (?, ?, ?, '逾期归还')""",
                (borrow_id, borrow['member_id'], amount)
            )

        db.commit()
        return True, "归还成功"

    @staticmethod
    def renew(borrow_id, extend_days=15):
        db = get_db()
        borrow = db.execute("SELECT * FROM borrows WHERE id = ?", (borrow_id,)).fetchone()
        if not borrow or borrow['status'] != 'borrowed':
            return False, "借阅记录无效"
        if borrow['renewed_count'] >= 2:
            return False, "已达到最大续借次数"

        due_date = datetime.strptime(borrow['due_date'], '%Y-%m-%d %H:%M:%S')
        new_due_date = due_date + timedelta(days=extend_days)

        db.execute(
            "UPDATE borrows SET due_date = ?, renewed_count = renewed_count + 1 WHERE id = ?",
            (new_due_date.strftime('%Y-%m-%d %H:%M:%S'), borrow_id)
        )
        db.commit()
        return True, "续借成功"

    @staticmethod
    def get_statistics():
        db = get_db()
        total_borrowed = db.execute(
            "SELECT COUNT(*) FROM borrows WHERE status = 'borrowed'"
        ).fetchone()[0]
        total_returned = db.execute(
            "SELECT COUNT(*) FROM borrows WHERE status = 'returned'"
        ).fetchone()[0]
        total_overdue = db.execute(
            "SELECT COUNT(*) FROM borrows WHERE status = 'borrowed' AND due_date < datetime('now')"
        ).fetchone()[0]
        return {
            'total_borrowed': total_borrowed,
            'total_returned': total_returned,
            'total_overdue': total_overdue
        }