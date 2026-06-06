from models.book import Book
from flask import current_app


class BookService:
    @staticmethod
    def list_books(category=None, search=None, page=1, per_page=20):
        return Book.get_all(category=category, search=search, page=page, per_page=per_page)

    @staticmethod
    def get_book(book_id):
        return Book.get_by_id(book_id)

    @staticmethod
    def create_book(data):
        existing = Book.get_by_isbn(data.get('isbn', ''))
        if existing:
            return None, "ISBN已存在"

        book_id = Book.create(
            isbn=data['isbn'],
            title=data['title'],
            author=data['author'],
            publisher=data.get('publisher'),
            publish_year=data.get('publish_year'),
            category=data.get('category'),
            description=data.get('description'),
            total_copies=int(data.get('total_copies', 1)),
            location=data.get('location'),
            cover_url=data.get('cover_url')
        )
        return book_id, None

    @staticmethod
    def update_book(book_id, data):
        book = Book.get_by_id(book_id)
        if not book:
            return False, "图书不存在"

        if 'isbn' in data and data['isbn'] != book['isbn']:
            existing = Book.get_by_isbn(data['isbn'])
            if existing and existing['id'] != book_id:
                return False, "ISBN已存在"

        Book.update(book_id, **data)
        return True, None

    @staticmethod
    def delete_book(book_id):
        book = Book.get_by_id(book_id)
        if not book:
            return False, "图书不存在"
        Book.delete(book_id)
        return True, None

    @staticmethod
    def get_categories():
        return Book.get_categories()

    @staticmethod
    def get_statistics():
        return Book.get_statistics()