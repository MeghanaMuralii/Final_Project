from app import app, db
from models import UserAnalysis
from datetime import datetime, timedelta
import random

def add_sample_data():
    """Add sample analysis data for testing the admin dashboard."""
    
    with app.app_context():
        # Clear existing data
        UserAnalysis.query.delete()
        db.session.commit()
        
        # Sample data
        stress_levels = ['Low', 'Medium', 'High']
        
        # Generate 30 sample records over the last 7 days
        for i in range(30):
            # Random date within last 7 days
            days_ago = random.randint(0, 6)
            hours_ago = random.randint(0, 23)
            created_at = datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)
            
            analysis = UserAnalysis(
                user_id=f'user_{random.randint(1, 10)}',
                age=random.randint(18, 65),
                sleep_hours=round(random.uniform(4, 10), 1),
                sleep_quality=random.randint(1, 10),
                stress_level=random.choice(stress_levels),
                created_at=created_at
            )
            
            db.session.add(analysis)
        
        db.session.commit()
        print(f"Added 30 sample analysis records to the database")

if __name__ == '__main__':
    add_sample_data()
