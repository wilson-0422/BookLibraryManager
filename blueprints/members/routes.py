from flask import render_template, request, redirect, url_for, flash, session
from services.member_service import MemberService
from services.fine_service import FineService
from middleware.auth import login_required
from . import members_bp


@members_bp.route('/')
@login_required
def list_members():
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)

    members, total = MemberService.list_members(search=search or None, page=page)

    per_page = 20
    total_pages = (total + per_page - 1) // per_page

    return render_template('members/list.html', members=members,
                           search=search, page=page,
                           total=total, total_pages=total_pages)


@members_bp.route('/<int:member_id>')
@login_required
def detail(member_id):
    member = MemberService.get_member(member_id)
    if not member:
        flash('会员不存在', 'danger')
        return redirect(url_for('members.list_members'))
    fines_total = FineService.get_member_fines_total(member_id)
    return render_template('members/detail.html', member=member, fines_total=fines_total)


@members_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        member_id, error = MemberService.create_member(request.form)
        if error:
            flash(error, 'danger')
            return render_template('members/create.html', form_data=request.form)

        flash('会员添加成功', 'success')
        return redirect(url_for('members.detail', member_id=member_id))

    return render_template('members/create.html', form_data={})


@members_bp.route('/<int:member_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(member_id):
    member = MemberService.get_member(member_id)
    if not member:
        flash('会员不存在', 'danger')
        return redirect(url_for('members.list_members'))

    if request.method == 'POST':
        success, error = MemberService.update_member(member_id, dict(request.form))
        if error:
            flash(error, 'danger')
            return render_template('members/edit.html', member=member)

        flash('会员信息更新成功', 'success')
        return redirect(url_for('members.detail', member_id=member_id))

    return render_template('members/edit.html', member=member)


@members_bp.route('/<int:member_id>/delete', methods=['POST'])
@login_required
def delete(member_id):
    success, error = MemberService.delete_member(member_id)
    if error:
        flash(error, 'danger')
    else:
        flash('会员已删除', 'success')
    return redirect(url_for('members.list_members'))