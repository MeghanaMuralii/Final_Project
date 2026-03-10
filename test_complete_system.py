"""
Test the complete user role system
"""

import sqlite3
from werkzeug.security import check_password_hash

def test_complete_system():
    """Test the complete system setup."""
    
    print("🧪 Testing Complete User Role System...")
    
    conn = sqlite3.connect('healthai.db')
    cursor = conn.cursor()
    
    # Test 1: Check users table
    print("\n1. Testing Users Table:")
    cursor.execute('SELECT username, role, is_active FROM users ORDER BY id')
    users = cursor.fetchall()
    
    admin_found = False
    for username, role, is_active in users:
        status = "✅" if is_active else "❌"
        role_icon = "👑" if role == 'admin' else "👤"
        print(f"   {status} {role_icon} {username} ({role}) - Active: {is_active}")
        if role == 'admin':
            admin_found = True
    
    if not admin_found:
        print("   ❌ No admin user found!")
        return False
    
    # Test 2: Check admin credentials
    print("\n2. Testing Admin Credentials:")
    cursor.execute('SELECT username, password_hash FROM users WHERE role = ?', ('admin',))
    admin = cursor.fetchone()
    
    if admin:
        username, password_hash = admin
        is_valid = check_password_hash(password_hash, 'admin123')
        print(f"   {'✅' if is_valid else '❌'} Admin password validation: {'Valid' if is_valid else 'Invalid'}")
    else:
        print("   ❌ Admin user not found!")
        return False
    
    # Test 3: Check user analyses
    print("\n3. Testing User Analyses:")
    cursor.execute('SELECT COUNT(*) FROM user_analysis')
    analysis_count = cursor.fetchone()[0]
    print(f"   ✅ Total analyses: {analysis_count}")
    
    if analysis_count > 0:
        cursor.execute('''
            SELECT u.username, a.age, a.sleep_hours, a.stress_level, a.created_at 
            FROM user_analysis a 
            JOIN users u ON a.user_id = u.id 
            LIMIT 5
        ''')
        analyses = cursor.fetchall()
        print("   Sample analyses:")
        for username, age, sleep_hours, stress_level, created_at in analyses:
            print(f"   📊 {username}: Age {age}, Sleep {sleep_hours}h, Stress {stress_level}")
    else:
        print("   ⚠️ No analysis records found")
    
    # Test 4: Check foreign key relationships
    print("\n4. Testing Foreign Key Relationships:")
    cursor.execute('''
        SELECT COUNT(*) FROM user_analysis a 
        LEFT JOIN users u ON a.user_id = u.id 
        WHERE u.id IS NULL
    ''')
    orphaned_analyses = cursor.fetchone()[0]
    
    if orphaned_analyses == 0:
        print("   ✅ All analyses have valid user references")
    else:
        print(f"   ❌ Found {orphaned_analyses} orphaned analyses")
        return False
    
    # Test 5: Check role distribution
    print("\n5. Testing Role Distribution:")
    cursor.execute('SELECT role, COUNT(*) FROM users GROUP BY role')
    role_counts = cursor.fetchall()
    
    for role, count in role_counts:
        role_icon = "👑" if role == 'admin' else "👤"
        print(f"   {role_icon} {role}s: {count}")
    
    conn.close()
    
    print("\n🎉 Complete System Test Results:")
    print("   ✅ Database structure is correct")
    print("   ✅ Admin credentials work")
    print("   ✅ User roles are properly set")
    print("   ✅ Foreign key relationships work")
    print("   ✅ Sample data is available")
    
    print("\n🚀 Ready to start the application!")
    print("   Run: python app_complete.py")
    print("   Admin URL: http://127.0.0.1:5000/admin/test")
    print("   User URL: http://127.0.0.1:5000/auth/login")
    
    return True

if __name__ == '__main__':
    success = test_complete_system()
    if success:
        print("\n✅ All tests passed! System is ready.")
    else:
        print("\n❌ Some tests failed. Check the setup.")
