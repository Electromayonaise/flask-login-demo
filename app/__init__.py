# app/__init__.py
from flask import Flask, redirect, url_for
from flask_login import current_user
from .auth import auth
from .auth.extensions import db, migrate, login_manager, bcrypt
from .auth.models import User

def create_app(config_object="config.Config"):
    app = Flask(__name__)
    app.config.from_object(config_object)

    # Extensiones
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    login_manager.login_view = 'auth.login'

    # SOLO el blueprint de auth en este mini-setup
    app.register_blueprint(auth, url_prefix="/auth")

    # user_loader (¡imprescindible para Flask-Login!)
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Raíz: si está logueado → dashboard; si no → login
    @app.route('/')
    def root():
        if current_user.is_authenticated:
            return redirect(url_for('auth.dashboard'))
        return redirect(url_for('auth.login'))

    return app
