from werkzeug.security import generate_password_hash, check_password_hash
from flask import render_template, request, redirect, session, url_for
from models import Account, ProfileData, db
from logs import record_activity
from datetime import datetime

def setup_auth_routes(app):
    @app.route('/register', methods=['GET', 'POST'])
    def register_account():
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['user_pass']
            password_confirm = request.form['user_pass_confirm']

            # Проверка совпадения паролей
            if password != password_confirm:
                return render_template('register.html', error_msg='Пароли не совпадают')

            # Проверка на существование пользователя
            if Account.query.filter_by(username=username).first():
                return render_template('register.html', error_msg='Пользователь уже существует')

            # Хеширование и подготовка моделей
            hashed_pass = generate_password_hash(password)
            new_acc = Account(username=username, password_hash=hashed_pass)
            new_prof = ProfileData(username=username)

            try:
                db.session.add(new_acc)
                db.session.add(new_prof)
                db.session.commit()

                # Инициализация сессии
                session.permanent = True
                session['username'] = username
                session['last_seen'] = datetime.now().timestamp()
                
                record_activity(username, 'REGISTER', 'SUCCESS')
                return redirect(url_for('show_main'))
            except Exception:
                db.session.rollback()
                record_activity(username, 'REGISTER', 'FAIL: DB Error')
                return render_template('register.html', error_msg='Ошибка при создании аккаунта')

        return render_template('register.html', error_msg=None)

    @app.route('/login', methods=['GET', 'POST'])
    def login_account():
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['user_pass']

            user = Account.query.filter_by(username=username).first()
            
            # Проверка учетных данных
            if not user or not check_password_hash(user.password_hash, password):
                record_activity(username, 'LOGIN', 'FAIL: Invalid credentials')
                return render_template('login.html', error_msg='Неверный логин или пароль')

            # Успешный вход
            session.permanent = True
            session['username'] = username
            session['last_seen'] = datetime.now().timestamp()
            
            record_activity(username, 'LOGIN', 'SUCCESS')
            return redirect(url_for('show_main'))

        if 'username' in session:
            return redirect(url_for('show_main'))
            
        return render_template('login.html', error_msg=None)

    @app.route('/logout')
    def logout_account():
        username = session.get('username', 'Unknown')
        record_activity(username, 'LOGOUT', 'SUCCESS')
        session.clear()
        return redirect(url_for('login_account'))