from flask import render_template, request, redirect, url_for, flash, session
from services.reservation_service import ReservationService
from services.book_service import BookService
from services.member_service import MemberService
from middleware.auth import login_required
from . import reservations_bp


@reservations_bp.route('/')
@login_required
def list_reservations():
    status = request.args.get('status', '')
    member_id = request.args.get('member_id', None, type=int)
    page = request.args.get('page', 1, type=int)

    reservations, total = ReservationService.list_reservations(
        status=status or None, member_id=member_id, page=page
    )

    per_page = 20
    total_pages = (total + per_page - 1) // per_page

    return render_template('reservations/list.html', reservations=reservations,
                           status=status, member_id=member_id,
                           page=page, total=total, total_pages=total_pages)


@reservations_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        book_id = request.form.get('book_id', type=int)
        member_id = request.form.get('member_id', type=int)

        rid, error = ReservationService.create_reservation(book_id, member_id)
        if error:
            flash(error, 'danger')
            books, _ = BookService.list_books(page=1, per_page=1000)
            members, _ = MemberService.list_members(page=1, per_page=1000)
            return render_template('reservations/create.html', books=books, members=members)

        flash('预约创建成功', 'success')
        return redirect(url_for('reservations.list_reservations'))

    books, _ = BookService.list_books(page=1, per_page=1000)
    members, _ = MemberService.list_members(page=1, per_page=1000)
    return render_template('reservations/create.html', books=books, members=members)


@reservations_bp.route('/<int:reservation_id>/cancel', methods=['POST'])
@login_required
def cancel(reservation_id):
    ReservationService.cancel_reservation(reservation_id)
    flash('预约已取消', 'success')
    return redirect(url_for('reservations.list_reservations'))


@reservations_bp.route('/<int:reservation_id>/fulfill', methods=['POST'])
@login_required
def fulfill(reservation_id):
    ReservationService.fulfill_reservation(reservation_id)
    flash('预约已履约', 'success')
    return redirect(url_for('reservations.list_reservations'))