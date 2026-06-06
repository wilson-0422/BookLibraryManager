from flask import Flask, render_template, redirect, url_for, session
from config import Config
from database import init_app as init_db
from blueprints import (auth_bp, books_bp, members_bp, borrows_bp,
                        reservations_bp, fines_bp, dashboard_bp)


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    init_db(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(books_bp)
    app.register_blueprint(members_bp)
    app.register_blueprint(borrows_bp)
    app.register_blueprint(reservations_bp)
    app.register_blueprint(fines_bp)
    app.register_blueprint(dashboard_bp)

    @app.route('/')
    def index():
        if 'user_id' in session:
            return redirect(url_for('dashboard.index'))
        return render_template('index.html')

    @app.errorhandler(404)
    def not_found(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template('errors/500.html'), 500

    @app.context_processor
    def inject_globals():
        return {
            'current_user': {
                'id': session.get('user_id'),
                'username': session.get('username'),
                'role': session.get('role'),
                'display_name': session.get('display_name')
            } if 'user_id' in session else None
        }

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)