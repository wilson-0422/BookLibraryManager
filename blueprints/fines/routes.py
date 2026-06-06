from flask import render_template, request, redirect, url_for, flash, session
from services.fine_service import FineService
from middleware.auth import login_required
from . import fines_bp


@fines_bp.route('/')
@login_required
def list_fines():
    status = request.args.get('status', '')
    member_id = request.args.get('member_id', None, type=int)
    page = request.args.get('page', 1, type=int)

    fines, total = FineService.list_fines(
        status=status or None, member_id=member_id, page=page
    )

    per_page = 20
    total_pages = (total + per_page - 1) // per_page

    return render_template('fines/list.html', fines=fines,
                           status=status, member_id=member_id,
                           page=page, total=total, total_pages=total_pages)


@fines_bp.route('/<int:fine_id>/pay', methods=['POST'])
@login_required
def pay(fine_id):
    FineService.pay_fine(fine_id)
    flash('罚款已缴纳', 'success')
    return redirect(url_for('fines.list_fines'))


@fines_bp.route('/<int:fine_id>/waive', methods=['POST'])
@login_required
def waive(fine_id):
    if session.get('role') != 'admin':
        flash('只有管理员才能免除罚款', 'danger')
        return redirect(url_for('fines.list_fines'))
    FineService.waive_fine(fine_id)
    flash('罚款已免除', 'success')
    return redirect(url_for('fines.list_fines'))