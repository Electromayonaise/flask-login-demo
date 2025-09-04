# app/auth/routes.py
from flask import request, render_template, redirect, url_for
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy.exc import IntegrityError
from . import auth
from ..auth.forms import RegisterForm, LoginForm
from ..auth.extensions import db
from ..auth.models import User

@auth.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if request.method == 'POST':
        if form.validate_on_submit():
            user = User(username=form.username.data)
            user.set_password(form.password.data)
            db.session.add(user)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                form.username.errors.append('El nombre de usuario ya existe')
                return render_template('register.html', form=form), 400
            return redirect(url_for('auth.login'))
        return render_template('register.html', form=form), 400
    return render_template('register.html', form=form)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if request.method == 'POST':
        if form.validate_on_submit():
            user = User.query.filter_by(username=form.username.data).first()
            if user and user.check_password(form.password.data):
                login_user(user)
                return redirect(url_for('auth.dashboard'))   # <-- cambio necesario
            form.password.errors.append('Credenciales inválidas')
            return render_template('login.html', form=form), 401
        return render_template('login.html', form=form), 400
    return render_template('login.html', form=form)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', username=current_user.username)  # placeholder