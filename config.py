import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'book-library-secret-key-change-in-production')
    DATABASE_PATH = os.environ.get('DATABASE_PATH', os.path.join(BASE_DIR, 'library.db'))
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = 86400
    BORROW_DURATION_DAYS = 30
    FINE_PER_DAY = 0.5
    MAX_BORROW_LIMIT = 5
    RESERVATION_EXPIRE_DAYS = 3