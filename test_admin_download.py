import requests
import sqlite3

# Test admin report download directly
print("Testing admin report download...")

# Check database first
conn = sqlite3.connect('healthai.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM user_analysis')
count = cursor.fetchone()[0]
print(f"Database has {count} analysis records")

if count > 0:
    try:
        # Try to access the admin report route
        response = requests.get('http://127.0.0.1:5000/download/admin-report')
        if response.status_code == 200:
            print("✅ Admin report download works!")
            print(f"Content type: {response.headers.get('Content-Type')}")
            print(f"Content disposition: {response.headers.get('Content-Disposition')}")
            print(f"Response size: {len(response.content)} bytes")
        else:
            print(f"❌ Admin report failed with status: {response.status_code}")
            print(response.text[:200])
    except Exception as e:
        print(f"❌ Cannot test admin report: {e}")
        print("Make sure the Flask app is running on http://127.0.0.1:5000")
else:
    print("❌ No analysis records found in database!")

conn.close()
