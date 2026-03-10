"""
Complete System Setup Script
This script sets up the complete user role system with admin and user functionality.
"""

import sqlite3
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

def setup_complete_system():
    """Setup the complete system with users and sample data."""
    
    # Connect to database
    conn = sqlite3.connect('healthai.db')
    cursor = conn.cursor()
    
    print("🚀 Setting up Complete User Role System...")
    
    # Drop existing tables if they exist
    cursor.execute('DROP TABLE IF EXISTS user_analysis')
    cursor.execute('DROP TABLE IF EXISTS users')
    conn.commit()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(80) UNIQUE NOT NULL,
            email VARCHAR(120) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            full_name VARCHAR(100) NOT NULL,
            role VARCHAR(20) DEFAULT 'user' NOT NULL,
            is_active BOOLEAN DEFAULT 1 NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create user_analysis table
    cursor.execute('''
        CREATE TABLE user_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            age INTEGER NOT NULL,
            sleep_hours REAL NOT NULL,
            sleep_quality INTEGER NOT NULL,
            stress_level VARCHAR(20) NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            bmi REAL,
            caffeine REAL,
            screen_time REAL,
            sleep_latency REAL,
            waso REAL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # Create admin user
    admin_password_hash = generate_password_hash('admin123')
    cursor.execute('''
        INSERT INTO users (username, email, password_hash, full_name, role, is_active)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', ('admin', 'admin@healthai.com', admin_password_hash, 'System Administrator', 'admin', 1))
    
    # Create sample regular users
    sample_users = [
        ('john_doe', 'john@example.com', 'John Doe', 'user'),
        ('jane_smith', 'jane@example.com', 'Jane Smith', 'user'),
        ('bob_wilson', 'bob@example.com', 'Bob Wilson', 'user'),
        ('alice_brown', 'alice@example.com', 'Alice Brown', 'user'),
        ('charlie_davis', 'charlie@example.com', 'Charlie Davis', 'user'),
        ('emma_jones', 'emma@example.com', 'Emma Jones', 'user'),
        ('frank_miller', 'frank@example.com', 'Frank Miller', 'user'),
        ('grace_taylor', 'grace@example.com', 'Grace Taylor', 'user')
    ]
    
    user_password_hash = generate_password_hash('password123')
    for username, email, full_name, role in sample_users:
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, full_name, role, is_active)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (username, email, user_password_hash, full_name, role, 1))
    
    conn.commit()
    print(f"✅ Created 1 admin user and {len(sample_users)} regular users")
    
    # Create sample analysis data for all users
    stress_levels = ['Low', 'Medium', 'High']
    sample_analyses = []
    
    # Generate analyses for each user
    for user_id in range(1, 9):  # Users 1-8
        num_analyses = random.randint(2, 6)  # Each user has 2-6 analyses
        
        for i in range(num_analyses):
            # Generate random date within last 30 days
            days_ago = random.randint(0, 30)
            analysis_date = datetime.now() - timedelta(days=days_ago)
            
            # Random health data
            age = random.randint(18, 65)
            sleep_hours = round(random.uniform(4.0, 10.0), 1)
            sleep_quality = random.randint(1, 10)
            stress_level = random.choice(stress_levels)
            bmi = round(random.uniform(18.5, 35.0), 1)
            caffeine = round(random.uniform(0, 5), 1)
            screen_time = round(random.uniform(1, 12), 1)
            sleep_latency = round(random.uniform(5, 60), 1)
            waso = round(random.uniform(0, 120), 1)
            
            sample_analyses.append((
                user_id, age, sleep_hours, sleep_quality, stress_level,
                analysis_date, bmi, caffeine, screen_time, sleep_latency, waso
            ))
    
    # Insert sample analyses one by one
    for analysis in sample_analyses:
        cursor.execute('''
            INSERT INTO user_analysis 
            (user_id, age, sleep_hours, sleep_quality, stress_level, created_at, bmi, caffeine, screen_time, sleep_latency, waso)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', analysis)
    
    conn.commit()
    print(f"✅ Created {len(sample_analyses)} sample analysis records")
    
    # Verify data
    cursor.execute('SELECT COUNT(*) FROM users')
    user_count = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM user_analysis')
    analysis_count = cursor.fetchone()[0]
    
    cursor.execute('SELECT username, role FROM users ORDER BY id')
    users = cursor.fetchall()
    
    print(f"\n📊 System Summary:")
    print(f"   Total Users: {user_count}")
    print(f"   Total Analyses: {analysis_count}")
    print(f"\n👥 Users Created:")
    for username, role in users:
        role_icon = "👑" if role == 'admin' else "👤"
        print(f"   {role_icon} {username} ({role})")
    
    print(f"\n🔐 Login Credentials:")
    print(f"   Admin: admin / admin123")
    print(f"   Users: john_doe, jane_smith, etc. / password123")
    
    conn.close()
    print(f"\n✅ Complete system setup finished successfully!")
    print(f"🚀 You can now start the app with: python app_complete.py")

if __name__ == '__main__':
    setup_complete_system()
