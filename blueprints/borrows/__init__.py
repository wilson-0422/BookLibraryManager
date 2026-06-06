from flask import Blueprint

borrows_bp = Blueprint('borrows', __name__, url_prefix='/borrows')

from . import routes