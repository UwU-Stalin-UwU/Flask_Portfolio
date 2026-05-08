import os
import credits as cr
from flask import Flask, render_template, request, redirect, url_for, session, abort
from flask_sqlalchemy import SQLAlchemy
from datetime import timedelta, datetime
from models import Account, ProfileData, db
from logs import init_log_db, record_activity

app = Flask(__name__)

app.config['SECRET_KEY'] = cr.secret_key
app.config['SQLALCHEMY_DATABASE_URI'] = cr.accountDB
app.config['SQLALCHEMY_BINDS'] = {
    'portfolio': cr.portfolioDB,
    'logs': cr.logDB
}
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=3)

db.init_app(app)

@app.route('/')
def home():
    if 'username' in session:
        return redirect(url_for('show_main'))
    return redirect(url_for('login_account'))

@app.before_request
def check_session_inactivity():
    if 'username' in session:
        last_active = session.get('last_seen', 0)
        current_time = datetime.now().timestamp()
        if current_time - last_active > 180: 
            session.clear()
            return redirect(url_for('login_account'))
        session['last_seen'] = current_time

@app.route('/dashboard')
def show_main():
    portfolio_list = ProfileData.query.all()
    return render_template('main.html', portfolio_list=portfolio_list)

@app.route('/profile/<username>')
def show_profile(username):
    profile_data = ProfileData.query.filter_by(username=username).first()
    if not profile_data:
        abort(404)
    return render_template('portfolio.html', profile_data=profile_data)

@app.route('/profile/<username>/manage', methods=['GET', 'POST'])
def manage_profile(username):
    if 'username' not in session:
        abort(403)
    if session['username'] != username:
        abort(403)

    profile_data = ProfileData.query.filter_by(username=username).first()
    if not profile_data:
        abort(404)

    if request.method == 'POST':
        profile_data.display_name = request.form['display_name']
        profile_data.bio_info = request.form['bio_info']
        profile_data.projects_list = request.form['projects_list']
        db.session.commit()
        record_activity(username, 'UPDATE_PROFILE', 'SUCCESS')
        return redirect(url_for('show_profile', username=username))

    return render_template('edit.html', profile_data=profile_data)

@app.errorhandler(403)
def handle_forbidden(error):
    return render_template('403.html'), 403

@app.errorhandler(404)
def handle_not_found(error):
    return render_template('404.html'), 404

from auth import setup_auth_routes
setup_auth_routes(app)

with app.app_context():
    db.create_all()
    init_log_db()

if __name__ == '__main__':
    app.run(debug=True, ssl_context='adhoc', port=5000)