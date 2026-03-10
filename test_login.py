from werkzeug.security import check_password_hash
import sqlite3

# Test password verification
conn = sqlite3.connect('healthai.db')
cursor = conn.cursor()

cursor.execute('SELECT username, password_hash, role FROM users WHERE username = ?', ('admin',))
admin = cursor.fetchone()

if admin:
    username, password_hash, role = admin
    print(f"Username: {username}")
    print(f"Role: {role}")
    print(f"Password hash: {password_hash[:50]}...")
    
    # Test password
    test_password = 'admin123'
    is_valid = check_password_hash(password_hash, test_password)
    print(f"Password '{test_password}' is valid: {is_valid}")
    
    # Test with wrong password
    is_valid_wrong = check_password_hash(password_hash, 'wrong')
    print(f"Password 'wrong' is valid: {is_valid_wrong}")

conn.close()
