from database import get_db


class Book:
    @staticmethod
    def get_all(category=None, search=None, page=1, per_page=20):
        db = get_db()
        conditions = []
        params = []

        if category:
            conditions.append("category = ?")
            params.append(category)

        if search:
            conditions.append("(title LIKE ? OR author LIKE ? OR isbn LIKE ?)")
            search_param = f"%{search}%"
            params.extend([search_param, search_param, search_param])

        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""

        count = db.execute(
            f"SELECT COUNT(*) FROM books{where_clause}", params
        ).fetchone()[0]

        offset = (page - 1) * per_page
        rows = db.execute(
            f"SELECT * FROM books{where_clause} ORDER BY created_at DESC LIMIT ? OFFSET ?",
            params + [per_page, offset]
        ).fetchall()

        return rows, count

    @staticmethod
    def get_by_id(book_id):
        db = get_db()
        return db.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()

    @staticmethod
    def get_by_isbn(isbn):
        db = get_db()
        return db.execute("SELECT * FROM books WHERE isbn = ?", (isbn,)).fetchone()

    @staticmethod
    def create(isbn, title, author, publisher=None, publish_year=None,
               category=None, description=None, total_copies=1, location=None, cover_url=None):
        db = get_db()
        cursor = db.execute(
            """INSERT INTO books (isbn, title, author, publisher, publish_year, category,
               description, total_copies, available_copies, location, cover_url)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (isbn, title, author, publisher, publish_year, category,
             description, total_copies, total_copies, location, cover_url)
        )
        db.commit()
        return cursor.lastrowid

    @staticmethod
    def update(book_id, **kwargs):
        db = get_db()
        allowed = {'isbn', 'title', 'author', 'publisher', 'publish_year',
                   'category', 'description', 'total_copies', 'available_copies',
                   'location', 'cover_url', 'status'}
        fields = {k: v for k, v in kwargs.items() if k in allowed}
        if not fields:
            return
        fields['updated_at'] = db.execute("SELECT datetime('now')").fetchone()[0]
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values()) + [book_id]
        db.execute(f"UPDATE books SET {set_clause} WHERE id = ?", values)
        db.commit()

    @staticmethod
    def delete(book_id):
        db = get_db()
        db.execute("DELETE FROM books WHERE id = ?", (book_id,))
        db.commit()

    @staticmethod
    def get_categories():
        db = get_db()
        rows = db.execute(
            "SELECT DISTINCT category FROM books WHERE category IS NOT NULL AND category != '' ORDER BY category"
        ).fetchall()
        return [r['category'] for r in rows]

    @staticmethod
    def get_statistics():
        db = get_db()
        total = db.execute("SELECT COUNT(*) FROM books").fetchone()[0]
        available = db.execute("SELECT COUNT(*) FROM books WHERE status = 'available'").fetchone()[0]
        borrowed = db.execute(
            "SELECT COUNT(DISTINCT book_id) FROM borrows WHERE status = 'borrowed'"
        ).fetchone()[0]
        categories = db.execute(
            "SELECT category, COUNT(*) as cnt FROM books WHERE category IS NOT NULL GROUP BY category"
        ).fetchall()
        return {
            'total': total,
            'available': available,
            'borrowed': borrowed,
            'categories': categories
        }