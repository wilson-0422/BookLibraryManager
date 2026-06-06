from .auth import auth_bp
from .books import books_bp
from .members import members_bp
from .borrows import borrows_bp
from .reservations import reservations_bp
from .fines import fines_bp
from .dashboard import dashboard_bp

__all__ = ['auth_bp', 'books_bp', 'members_bp', 'borrows_bp',
           'reservations_bp', 'fines_bp', 'dashboard_bp']