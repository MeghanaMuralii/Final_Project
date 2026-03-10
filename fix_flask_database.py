import sqlite3
from werkzeug.security import generate_password_hash
from datetime import datetime

# Create the correct database for Flask app
conn = sqlite3.connect('healthai.db')
cursor = conn.cursor()

# Drop and recreate tables
cursor.execute('DROP TABLE IF EXISTS users')
cursor.execute('DROP TABLE IF EXISTS user_analysis')

# Create users table
cursor.execute('''
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT DEFAULT 'user',
        is_active BOOLEAN DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
''')

# Create user_analysis table
cursor.execute('''
    CREATE TABLE user_analysis (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        age INTEGER,
        sleep_hours REAL,
        sleep_quality INTEGER,
        stress_level TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
''')

# Create admin user
admin_password = generate_password_hash('admin123')
cursor.execute('''
    INSERT INTO users (username, email, password_hash, full_name, role)
    VALUES (?, ?, ?, ?, ?)
''', ('admin', 'admin@healthai.com', admin_password, 'System Administrator', 'admin'))

# Create sample users
users_data = [
    ('john_doe', 'john@example.com', 'John Doe', 'user'),
    ('jane_smith', 'jane@example.com', 'Jane Smith', 'user'),
    ('bob_wilson', 'bob@example.com', 'Bob Wilson', 'user'),
    ('alice_brown', 'alice@example.com', 'Alice Brown', 'user'),
    ('charlie_davis', 'charlie@example.com', 'Charlie Davis', 'user')
]

for username, email, full_name, role in users_data:
    password = generate_password_hash('password123')
    cursor.execute('''
        INSERT INTO users (username, email, password_hash, full_name, role)
        VALUES (?, ?, ?, ?, ?)
    ''', (username, email, password, full_name, role))

# Generate sample analysis data
import random
stress_levels = ['Low', 'Medium', 'High']

for user_id in range(1, 6):  # Admin + 5 users
    for i in range(random.randint(3, 7)):
        cursor.execute('''
            INSERT INTO user_analysis (user_id, age, sleep_hours, sleep_quality, stress_level)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            user_id,
            random.randint(18, 65),
            round(random.uniform(4, 10), 1),
            random.randint(1, 10),
            random.choice(stress_levels)
        ))

conn.commit()
conn.close()

print("Flask database created successfully!")
print("Admin login: admin / admin123")
print("User login: john_doe / password123")
