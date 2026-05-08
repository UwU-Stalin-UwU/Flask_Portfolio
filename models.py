from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Account(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

class ProfileData(db.Model):
    __tablename__ = 'portfolios'
    __bind_key__ = 'portfolio'  
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    display_name = db.Column(db.Text, default='')
    bio_info = db.Column(db.Text, default='')
    projects_list = db.Column(db.Text, default='')