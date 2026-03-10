import sqlite3

# Fix user roles in database
conn = sqlite3.connect('healthai.db')
cursor = conn.cursor()

# Check current users
cursor.execute('SELECT username, role FROM users')
users = cursor.fetchall()

print("Current users and their roles:")
for user in users:
    print(f"  {user[0]} - {user[1]}")

# Fix any non-admin users that might have admin role
cursor.execute('UPDATE users SET role = ? WHERE role = ? AND username != ?', ('user', 'admin', 'admin'))
conn.commit()

# Check updated users
cursor.execute('SELECT username, role FROM users')
users = cursor.fetchall()

print("\nUpdated users and their roles:")
for user in users:
    print(f"  {user[0]} - {user[1]}")

conn.close()
print("\nUser roles fixed successfully!")
