from models.borrow import Borrow
from models.book import Book
from models.member import Member
from flask import current_app


class BorrowService:
    @staticmethod
    def list_borrows(status=None, member_id=None, page=1, per_page=20):
        return Borrow.get_all(status=status, member_id=member_id, page=page, per_page=per_page)

    @staticmethod
    def get_borrow(borrow_id):
        return Borrow.get_by_id(borrow_id)

    @staticmethod
    def create_borrow(book_id, member_id, created_by):
        book = Book.get_by_id(book_id)
        if not book:
            return None, "图书不存在"
        if book['available_copies'] <= 0 or book['status'] == 'unavailable':
            return None, "图书库存不足"

        member = Member.get_by_id(member_id)
        if not member:
            return None, "会员不存在"
        if not member['is_active']:
            return None, "会员账户已被停用"

        active_count = Member.get_active_borrows_count(member_id)
        if active_count >= member['max_borrow_limit']:
            return None, f"已达到最大借阅数量限制({member['max_borrow_limit']}本)"

        borrow_duration = current_app.config.get('BORROW_DURATION_DAYS', 30)
        borrow_id = Borrow.create(book_id, member_id, created_by, borrow_duration)
        return borrow_id, None

    @staticmethod
    def return_book(borrow_id):
        return Borrow.return_book(borrow_id)

    @staticmethod
    def renew_book(borrow_id):
        return Borrow.renew(borrow_id)

    @staticmethod
    def get_statistics():
        return Borrow.get_statistics()