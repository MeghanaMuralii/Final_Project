import sqlite3

# Test registration by checking if new users get 'user' role
conn = sqlite3.connect('healthai.db')
cursor = conn.cursor()

# Check current users
cursor.execute('SELECT username, role FROM users ORDER BY id DESC LIMIT 5')
users = cursor.fetchall()

print("Recent users and their roles:")
for user in users:
    print(f"  {user[0]} - {user[1]}")

conn.close()
print("\nRegistration test completed!")
