from flask import render_template, request, redirect, url_for, flash, session
from services.borrow_service import BorrowService
from services.book_service import BookService
from services.member_service import MemberService
from middleware.auth import login_required
from . import borrows_bp


@borrows_bp.route('/')
@login_required
def list_borrows():
    status = request.args.get('status', '')
    member_id = request.args.get('member_id', None, type=int)
    page = request.args.get('page', 1, type=int)

    borrows, total = BorrowService.list_borrows(
        status=status or None, member_id=member_id, page=page
    )

    per_page = 20
    total_pages = (total + per_page - 1) // per_page

    return render_template('borrows/list.html', borrows=borrows,
                           status=status, member_id=member_id,
                           page=page, total=total, total_pages=total_pages)


@borrows_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        book_id = request.form.get('book_id', type=int)
        member_id = request.form.get('member_id', type=int)

        borrow_id, error = BorrowService.create_borrow(book_id, member_id, session['user_id'])
        if error:
            flash(error, 'danger')
            books, _ = BookService.list_books(page=1, per_page=1000)
            members, _ = MemberService.list_members(page=1, per_page=1000)
            return render_template('borrows/create.html', books=books, members=members)

        flash('借阅登记成功', 'success')
        return redirect(url_for('borrows.list_borrows'))

    books, _ = BookService.list_books(page=1, per_page=1000)
    members, _ = MemberService.list_members(page=1, per_page=1000)
    return render_template('borrows/create.html', books=books, members=members)


@borrows_bp.route('/<int:borrow_id>/return', methods=['POST'])
@login_required
def return_book(borrow_id):
    success, message = BorrowService.return_book(borrow_id)
    if success:
        flash(message, 'success')
    else:
        flash(message, 'danger')
    return redirect(url_for('borrows.list_borrows'))


@borrows_bp.route('/<int:borrow_id>/renew', methods=['POST'])
@login_required
def renew(borrow_id):
    success, message = BorrowService.renew_book(borrow_id)
    if success:
        flash(message, 'success')
    else:
        flash(message, 'danger')
    return redirect(url_for('borrows.list_borrows'))