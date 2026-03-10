from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this in production

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///healthai.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize Database
db = SQLAlchemy(app)

# Import UserAnalysis model
from models import UserAnalysis

# --- ADMIN AUTHENTICATION ---
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_admin'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# --- ADMIN ROUTES ---

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['is_admin'] = True
            session['admin_username'] = username
            flash('Admin login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            return render_template('admin_login.html', error='Invalid username or password')
    
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    """Admin logout."""
    session.pop('is_admin', None)
    session.pop('admin_username', None)
    flash('Admin logged out successfully!', 'info')
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    """Admin dashboard with analytics."""
    
    # Get all analysis records
    analyses = UserAnalysis.query.all()
    
    # Calculate summary statistics
    total_analyses = len(analyses)
    high_stress_count = len([a for a in analyses if a.stress_level == 'High'])
    low_sleep_quality_count = len([a for a in analyses if a.sleep_quality <= 4])
    avg_sleep_hours = sum([a.sleep_hours for a in analyses]) / len(analyses) if analyses else 0
    
    # Stress level distribution
    stress_levels = ['Low', 'Medium', 'High']
    stress_level_data = [
        len([a for a in analyses if a.stress_level == 'Low']),
        len([a for a in analyses if a.stress_level == 'Medium']),
        len([a for a in analyses if a.stress_level == 'High'])
    ]
    
    # Sleep quality distribution
    low_quality_count = len([a for a in analyses if a.sleep_quality <= 4])
    normal_quality_count = len([a for a in analyses if a.sleep_quality > 4])
    sleep_quality_data = [low_quality_count, normal_quality_count]
    
    # Last 7 days data
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=7)
    recent_analyses = [a for a in analyses if a.created_at >= start_date]
    
    # Generate last 7 days labels and data
    last_7_days_labels = []
    last_7_days_data = []
    
    for i in range(7):
        date = end_date - timedelta(days=6-i)
        date_str = date.strftime('%b %d')
        last_7_days_labels.append(date_str)
        
        # Count analyses for this date
        day_count = len([a for a in recent_analyses 
                       if a.created_at.date() == date.date()])
        last_7_days_data.append(day_count)
    
    return render_template('admin_dashboard.html',
                       total_analyses=total_analyses,
                       high_stress_count=high_stress_count,
                       low_sleep_quality_count=low_sleep_quality_count,
                       avg_sleep_hours=avg_sleep_hours,
                       stress_level_data=stress_level_data,
                       sleep_quality_data=sleep_quality_data,
                       last_7_days_labels=last_7_days_labels,
                       last_7_days_data=last_7_days_data)

# --- API ROUTE FOR DATA COLLECTION ---
@app.route('/api/analysis', methods=['POST'])
def submit_analysis():
    """API endpoint to submit user analysis data."""
    try:
        data = request.get_json()
        
        # Create new analysis record
        analysis = UserAnalysis(
            user_id=data.get('user_id'),
            age=data.get('age'),
            sleep_hours=data.get('sleep_hours'),
            sleep_quality=data.get('sleep_quality'),
            stress_level=data.get('stress_level')
        )
        
        db.session.add(analysis)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Analysis saved successfully'})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# --- CREATE DATABASE TABLES ---
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)
