from flask import render_template, request, redirect, url_for, flash, session
from models.user import User
from . import auth_bp


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('请输入用户名和密码', 'danger')
            return render_template('auth/login.html')

        user = User.get_by_username(username)
        if not user or not User.verify_password(user, password):
            flash('用户名或密码错误', 'danger')
            return render_template('auth/login.html')

        if not user['is_active']:
            flash('账户已被停用，请联系管理员', 'danger')
            return render_template('auth/login.html')

        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        session['display_name'] = user['display_name']
        session.permanent = True

        flash(f'欢迎回来，{user["display_name"]}！', 'success')
        return redirect(url_for('dashboard.index'))

    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        display_name = request.form.get('display_name', '').strip()
        email = request.form.get('email', '').strip()

        if not username or not password or not display_name:
            flash('请填写必填字段', 'danger')
            return render_template('auth/register.html')

        if password != confirm_password:
            flash('两次密码输入不一致', 'danger')
            return render_template('auth/register.html')

        if len(password) < 6:
            flash('密码长度至少6位', 'danger')
            return render_template('auth/register.html')

        existing = User.get_by_username(username)
        if existing:
            flash('用户名已存在', 'danger')
            return render_template('auth/register.html')

        User.create(username, password, 'librarian', display_name, email or None)
        flash('注册成功，请登录', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('已退出登录', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    user = User.get_by_id(session['user_id'])
    return render_template('auth/profile.html', user=user)