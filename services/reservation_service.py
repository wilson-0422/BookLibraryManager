from models.reservation import Reservation
from models.book import Book
from models.member import Member
from flask import current_app


class ReservationService:
    @staticmethod
    def list_reservations(status=None, member_id=None, page=1, per_page=20):
        return Reservation.get_all(status=status, member_id=member_id, page=page, per_page=per_page)

    @staticmethod
    def get_reservation(reservation_id):
        return Reservation.get_by_id(reservation_id)

    @staticmethod
    def create_reservation(book_id, member_id):
        book = Book.get_by_id(book_id)
        if not book:
            return None, "图书不存在"

        member = Member.get_by_id(member_id)
        if not member:
            return None, "会员不存在"

        expire_days = current_app.config.get('RESERVATION_EXPIRE_DAYS', 3)
        rid, error = Reservation.create(book_id, member_id, expire_days)
        return rid, error

    @staticmethod
    def cancel_reservation(reservation_id):
        Reservation.cancel(reservation_id)

    @staticmethod
    def fulfill_reservation(reservation_id):
        Reservation.fulfill(reservation_id)

    @staticmethod
    def get_statistics():
        return Reservation.get_statistics()