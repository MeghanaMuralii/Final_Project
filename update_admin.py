import sqlite3
from werkzeug.security import generate_password_hash

# Update admin credentials to be absolutely sure
conn = sqlite3.connect('healthai.db')
cursor = conn.cursor()

# Delete existing admin user
cursor.execute('DELETE FROM users WHERE username = ?', ('admin',))

# Create new admin user with fresh password
admin_password = generate_password_hash('admin123')
cursor.execute('''
    INSERT INTO users (username, email, password_hash, full_name, role)
    VALUES (?, ?, ?, ?, ?)
''', ('admin', 'admin@healthai.com', admin_password, 'System Administrator', 'admin'))

conn.commit()
conn.close()

print("Admin user updated successfully!")
print("Username: admin")
print("Password: admin123")
print("Try the admin login now!")
