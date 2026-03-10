#!/usr/bin/env python3
"""
Database Initialization Script for HealthAI Assistant
Run this script once to create the database and add initial users
"""

from app import app, db, User
import sys

def init_database():
    """Initialize the database with tables and default users"""
    with app.app_context():
        # Create all database tables
        print("Creating database tables...")
        db.create_all()
        print("✓ Database tables created successfully!")
        
        # Check if users already exist
        if User.query.first():
            print("⚠ Users already exist in the database. Skipping user creation.")
            return
        
        # Create default users
        print("Creating default users...")
        
        # Admin user
        admin = User(
            username='admin',
            email='admin@healthai.com',
            full_name='System Administrator',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        # Doctor user
        doctor = User(
            username='doctor',
            email='doctor@healthai.com',
            full_name='Dr. Smith',
            role='doctor'
        )
        doctor.set_password('doc123')
        db.session.add(doctor)
        
        # Regular user
        user = User(
            username='user',
            email='user@healthai.com',
            full_name='Demo User',
            role='user'
        )
        user.set_password('user123')
        db.session.add(user)
        
        # Commit all users to database
        db.session.commit()
        print("✓ Default users created successfully!")
        
        print("\n=== Default Login Credentials ===")
        print("Admin: username='admin', password='admin123'")
        print("Doctor: username='doctor', password='doc123'")
        print("User: username='user', password='user123'")
        print("==================================\n")
        
        print("Database initialization completed!")

if __name__ == '__main__':
    try:
        init_database()
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        sys.exit(1)
