import sqlite3
from werkzeug.security import check_password_hash

# Check admin credentials
conn = sqlite3.connect('healthai.db')
cursor = conn.cursor()

# Find admin user
cursor.execute('SELECT username, password_hash, role FROM users WHERE role = ?', ('admin',))
admin = cursor.fetchone()

if admin:
    username, password_hash, role = admin
    print(f"Admin user found: {username}")
    print(f"Role: {role}")
    print(f"Password hash exists: {password_hash is not None}")
    
    # Test common passwords
    test_passwords = ['admin123', 'admin', 'password']
    for pwd in test_passwords:
        if password_hash:
            result = check_password_hash(password_hash, pwd)
            print(f"Password '{pwd}' valid: {result}")
        else:
            print(f"No password hash to test '{pwd}'")
else:
    print("No admin user found!")
    
    # Check all users
    cursor.execute('SELECT username, role FROM users')
    users = cursor.fetchall()
    print(f"All users: {len(users)}")
    for user in users:
        print(f"  - {user[0]} (role: {user[1]})")

conn.close()
