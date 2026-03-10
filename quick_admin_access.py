from flask import Flask
from models import db, User
from werkzeug.security import check_password_hash
import sqlite3

# Quick test to verify admin login works
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///healthai.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    # Get admin user
    admin = User.query.filter_by(username='admin').first()
    
    if admin:
        print(f"Admin user found: {admin.username}")
        print(f"Role: {admin.role}")
        print(f"Is Admin: {admin.is_admin()}")
        print(f"Active: {admin.is_active}")
        
        # Test passwords
        test_passwords = ['admin123', 'admin', 'password']
        for pwd in test_passwords:
            result = admin.check_password(pwd)
            print(f"Password '{pwd}' valid: {result}")
    else:
        print("Admin user not found!")
        
        # Check all users
        users = User.query.all()
        print(f"Total users: {len(users)}")
        for user in users:
            print(f"  - {user.username} (role: {user.role})")
