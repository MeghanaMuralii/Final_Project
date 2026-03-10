import sqlite3

# Check analysis records
conn = sqlite3.connect('healthai.db')
cursor = conn.cursor()

# Get total count
cursor.execute('SELECT COUNT(*) FROM user_analysis')
count = cursor.fetchone()[0]
print(f'Total analysis records: {count}')

if count > 0:
    # Get sample records
    cursor.execute('SELECT user_id, age, sleep_hours, sleep_quality, stress_level FROM user_analysis LIMIT 5')
    records = cursor.fetchall()
    print('Sample records:')
    for r in records:
        print(f'  User {r[0]}: Age {r[1]}, Sleep {r[2]}h, Quality {r[3]}, Stress {r[4]}')
else:
    print('No analysis records found!')

conn.close()
