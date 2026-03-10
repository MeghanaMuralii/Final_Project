import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask
from models import db, UserAnalysis
from pdf_generator import PDFReportGenerator
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///healthai.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

def test_admin_report():
    with app.app_context():
        # Get all analyses
        all_analyses = UserAnalysis.query.all()
        all_users_data = []
        
        for analysis in all_analyses:
            try:
                analysis_dict = analysis.to_dict()
                all_users_data.append(analysis_dict)
            except Exception as e:
                print(f"Error processing analysis {analysis.id}: {e}")
                continue
        
        print(f"Found {len(all_users_data)} user analyses for admin report")
        
        if len(all_users_data) > 0:
            print("Sample user data:")
            for i, user in enumerate(all_users_data[:2]):
                print(f"  {i+1}. {user.get('username', 'N/A')} - {user.get('stress_level', 'N/A')} stress")
        
        # Test PDF generation
        try:
            pdf_generator = PDFReportGenerator()
            pdf_buffer = pdf_generator.generate_admin_report(all_users_data)
            print("PDF generation successful!")
            return True
        except Exception as e:
            print(f"PDF generation failed: {e}")
            return False

if __name__ == '__main__':
    success = test_admin_report()
    if success:
        print("✅ Admin report test passed!")
    else:
        print("❌ Admin report test failed!")
