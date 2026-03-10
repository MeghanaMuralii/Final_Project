import sqlite3
from werkzeug.security import generate_password_hash

# Update admin password
conn = sqlite3.connect('healthai.db')
cursor = conn.cursor()

# Update admin password
admin_password = generate_password_hash('admin123')
cursor.execute('UPDATE users SET password_hash = ? WHERE username = ?', (admin_password, 'admin'))

conn.commit()
conn.close()

print("Admin password updated successfully!")
print("Username: admin")
print("Password: admin123")
