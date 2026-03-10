import sqlite3
from datetime import datetime, timedelta
import random

def create_sample_data():
    """Create sample data directly using SQLite."""
    
    # Connect to database
    conn = sqlite3.connect('healthai.db')
    cursor = conn.cursor()
    
    # Create table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            age INTEGER,
            sleep_hours REAL,
            sleep_quality INTEGER,
            stress_level TEXT,
            created_at DATETIME
        )
    ''')
    
    # Clear existing data
    cursor.execute('DELETE FROM user_analysis')
    
    # Sample data
    stress_levels = ['Low', 'Medium', 'High']
    
    # Generate 30 sample records over the last 7 days
    for i in range(30):
        # Random date within last 7 days
        days_ago = random.randint(0, 6)
        hours_ago = random.randint(0, 23)
        created_at = datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)
        
        cursor.execute('''
            INSERT INTO user_analysis (user_id, age, sleep_hours, sleep_quality, stress_level, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            f'user_{random.randint(1, 10)}',
            random.randint(18, 65),
            round(random.uniform(4, 10), 1),
            random.randint(1, 10),
            random.choice(stress_levels),
            created_at
        ))
    
    conn.commit()
    conn.close()
    print("Created 30 sample analysis records in the database")

if __name__ == '__main__':
    create_sample_data()
