from flask import render_template, request, redirect, url_for, flash, session
from services.book_service import BookService
from middleware.auth import login_required
from . import books_bp


@books_bp.route('/')
@login_required
def list_books():
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)

    books, total = BookService.list_books(category=category or None, search=search or None, page=page)
    categories = BookService.get_categories()

    per_page = 20
    total_pages = (total + per_page - 1) // per_page

    return render_template('books/list.html', books=books, categories=categories,
                           category=category, search=search, page=page,
                           total=total, total_pages=total_pages)


@books_bp.route('/<int:book_id>')
@login_required
def detail(book_id):
    book = BookService.get_book(book_id)
    if not book:
        flash('图书不存在', 'danger')
        return redirect(url_for('books.list_books'))
    return render_template('books/detail.html', book=book)


@books_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        book_id, error = BookService.create_book(request.form)
        if error:
            flash(error, 'danger')
            return render_template('books/create.html', form_data=request.form)

        flash('图书添加成功', 'success')
        return redirect(url_for('books.detail', book_id=book_id))

    return render_template('books/create.html', form_data={})


@books_bp.route('/<int:book_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(book_id):
    book = BookService.get_book(book_id)
    if not book:
        flash('图书不存在', 'danger')
        return redirect(url_for('books.list_books'))

    if request.method == 'POST':
        success, error = BookService.update_book(book_id, dict(request.form))
        if error:
            flash(error, 'danger')
            return render_template('books/edit.html', book=book)

        flash('图书信息更新成功', 'success')
        return redirect(url_for('books.detail', book_id=book_id))

    return render_template('books/edit.html', book=book)


@books_bp.route('/<int:book_id>/delete', methods=['POST'])
@login_required
def delete(book_id):
    success, error = BookService.delete_book(book_id)
    if error:
        flash(error, 'danger')
    else:
        flash('图书已删除', 'success')
    return redirect(url_for('books.list_books'))