import sqlite3

conn = sqlite3.connect('healthai.db')
cursor = conn.cursor()

print("=== Users in Database ===")
cursor.execute('SELECT id, username, role, is_active FROM users')
users = cursor.fetchall()
for user in users:
    print(f"ID: {user[0]}, Username: {user[1]}, Role: {user[2]}, Active: {user[3]}")

print("\n=== Checking Admin User ===")
cursor.execute('SELECT username, role, password_hash FROM users WHERE username = ?', ('admin',))
admin = cursor.fetchone()
if admin:
    print(f"Admin found: {admin[0]}, Role: {admin[1]}")
    print(f"Password hash exists: {'Yes' if admin[2] else 'No'}")
else:
    print("Admin user not found!")

conn.close()
