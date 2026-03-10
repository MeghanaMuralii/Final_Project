import sqlite3
from datetime import datetime, timedelta
import random
from werkzeug.security import generate_password_hash

def setup_database():
    """Setup the database with users and sample data."""
    
    # Connect to database
    conn = sqlite3.connect('healthai.db')
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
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
        CREATE TABLE IF NOT EXISTS user_analysis (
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
    
    # Clear existing data
    cursor.execute('DELETE FROM users')
    cursor.execute('DELETE FROM user_analysis')
    
    # Create admin user
    admin_password = generate_password_hash('admin123')
    cursor.execute('''
        INSERT INTO users (username, email, password_hash, full_name, role)
        VALUES (?, ?, ?, ?, ?)
    ''', ('admin', 'admin@healthai.com', admin_password, 'System Administrator', 'admin'))
    
    # Create normal users
    users_data = [
        ('john_doe', 'john@example.com', 'John Doe', 'user'),
        ('jane_smith', 'jane@example.com', 'Jane Smith', 'user'),
        ('bob_wilson', 'bob@example.com', 'Bob Wilson', 'user'),
        ('alice_brown', 'alice@example.com', 'Alice Brown', 'user'),
        ('charlie_davis', 'charlie@example.com', 'Charlie Davis', 'user')
    ]
    
    user_ids = []
    for username, email, full_name, role in users_data:
        password = generate_password_hash('password123')
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, full_name, role)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, email, password, full_name, role))
        user_ids.append(cursor.lastrowid)
    
    # Generate sample analysis data
    stress_levels = ['Low', 'Medium', 'High']
    
    for user_id in user_ids:
        # Generate 3-5 analyses per user
        num_analyses = random.randint(3, 5)
        
        for i in range(num_analyses):
            # Random date within last 30 days
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            created_at = datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)
            
            cursor.execute('''
                INSERT INTO user_analysis (user_id, age, sleep_hours, sleep_quality, stress_level, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                random.randint(18, 65),
                round(random.uniform(4, 10), 1),
                random.randint(1, 10),
                random.choice(stress_levels),
                created_at
            ))
    
    conn.commit()
    conn.close()
    
    print("Database setup complete!")
    print("Admin login: admin / admin123")
    print("User login: john_doe / password123")
    print("User login: jane_smith / password123")

if __name__ == '__main__':
    setup_database()
