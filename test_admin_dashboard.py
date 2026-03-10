from flask import Flask
from models import db, User, UserAnalysis
from datetime import datetime, timedelta
import random

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///healthai.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    # Check if admin user exists
    admin = User.query.filter_by(username='admin').first()
    print(f"Admin user found: {admin is not None}")
    
    if admin:
        print(f"Admin username: {admin.username}")
        print(f"Admin role: {admin.role}")
        print(f"Admin is_admin: {admin.is_admin()}")
    
    # Check analysis data
    analyses = UserAnalysis.query.all()
    print(f"Total analyses: {len(analyses)}")
    
    if len(analyses) > 0:
        # Calculate summary statistics
        total_analyses = len(analyses)
        high_stress_count = len([a for a in analyses if a.stress_level == 'High'])
        sleep_disorder_count = len([a for a in analyses if a.determine_sleep_disorder() != 'Normal Sleep Pattern'])
        low_sleep_quality_count = len([a for a in analyses if a.sleep_quality <= 4])
        
        print(f"High stress count: {high_stress_count}")
        print(f"Sleep disorder count: {sleep_disorder_count}")
        print(f"Low sleep quality count: {low_sleep_quality_count}")
        
        # Prepare data for charts
        stress_level_data = [
            len([a for a in analyses if a.stress_level == 'Low']),
            len([a for a in analyses if a.stress_level == 'Medium']),
            len([a for a in analyses if a.stress_level == 'High'])
        ]
        
        print(f"Stress level data: {stress_level_data}")
        
        # Test to_dict method
        if analyses:
            print("Testing to_dict method...")
            try:
                test_dict = analyses[0].to_dict()
                print(f"to_dict works: {test_dict}")
            except Exception as e:
                print(f"to_dict error: {e}")
    else:
        print("No analysis data found!")
