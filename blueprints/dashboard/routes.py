from flask import render_template, session, redirect, url_for
from services.book_service import BookService
from services.member_service import MemberService
from services.borrow_service import BorrowService
from services.reservation_service import ReservationService
from services.fine_service import FineService
from middleware.auth import login_required
from . import dashboard_bp


@dashboard_bp.route('/')
@login_required
def index():
    book_stats = BookService.get_statistics()
    member_stats = MemberService.get_statistics()
    borrow_stats = BorrowService.get_statistics()
    reservation_stats = ReservationService.get_statistics()
    fine_stats = FineService.get_statistics()

    return render_template('dashboard/index.html',
                           book_stats=book_stats,
                           member_stats=member_stats,
                           borrow_stats=borrow_stats,
                           reservation_stats=reservation_stats,
                           fine_stats=fine_stats)