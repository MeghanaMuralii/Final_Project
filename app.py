from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash, make_response
import pickle
import numpy as np
from google import genai 
from functools import wraps
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import io

# Import updated models and PDF generator
from models import db, User, UserAnalysis
from pdf_generator import PDFReportGenerator

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this in production

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///healthai.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize Database
db.init_app(app)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# PDF Generator
pdf_generator = PDFReportGenerator()

# --- ROLE DECORATORS ---
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Admin access required!', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def user_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Login required!', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# 1. SETUP GEMINI CLIENT
try:
    client = genai.Client(api_key="AIzaSyDGSu5EodvHfZSjSQOK0LDaGfBTDvo6Bvo")
    print(" Gemini AI client initialized successfully")
except Exception as e:
    print(f" Gemini AI client initialization failed: {e}")
    client = None

try:
    model = pickle.load(open('models/sleep_model.pkl', 'rb'))
    print("Sleep model loaded successfully")
except Exception as e:
    print(f"Error loading model: {e}")
    print("Using fallback prediction system...")
    model = None

def get_analysis_details(code):
    analysis = {
        0: ("Healthy / Low Stress", "Excellent patterns! Keep maintaining this routine.", ["General Physician"]),
        1: ("Fair / Medium Stress", "Moderate stress detected. Consider reducing screen time.", ["Wellness Coach", "General Physician"]),
        2: ("Poor / High Stress", "Warning: High stress levels. Consultation recommended.", ["Dr. R. Nair (Neurologist)", "Psychologist"])
    }
    return analysis.get(code, ("Unknown", "N/A", []))

# --- PAGE ROUTES ---

@app.route('/')
def landing():
    """Initial professional landing page entry point."""
    return render_template('landing.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Handle user registration."""
    if request.method == 'POST':
        try:
            # Get form data
            full_name = request.form.get('full_name', '').strip()
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '')
            confirm_password = request.form.get('confirm_password', '')
            # Force role to be 'user' for regular registrations
            role = 'user'
            terms = request.form.get('terms')
            
            # Validation
            if not all([full_name, username, email, password, confirm_password]):
                return render_template('register.html', error='All fields are required!')
            
            if password != confirm_password:
                return render_template('register.html', error='Passwords do not match!')
            
            if len(password) < 8:
                return render_template('register.html', error='Password must be at least 8 characters long!')
            
            if not terms:
                return render_template('register.html', error='You must agree to the Terms of Service!')
            
            # Check if user already exists
            if User.query.filter_by(username=username).first():
                return render_template('register.html', error='Username already exists!')
            
            if User.query.filter_by(email=email).first():
                return render_template('register.html', error='Email already registered!')
            
            # Create new user
            new_user = User(
                username=username,
                email=email,
                full_name=full_name,
                role=role
            )
            new_user.set_password(password)
            
            # Save to database
            db.session.add(new_user)
            db.session.commit()
            
            return render_template('register.html', 
                success=f'Account created successfully! You can now login with your username: {username}')
            
        except Exception as e:
            print(f"Registration Error: {e}")
            return render_template('register.html', error='An error occurred during registration. Please try again.')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Query user from database
        user = User.query.filter_by(username=username).first()
        
        # Check credentials
        if user and user.check_password(password) and user.is_active:
            login_user(user)
            flash(f'Welcome back, {user.full_name}!', 'success')
            
            # Redirect based on role
            if user.is_admin():
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password. Please try again.', 'error')
            return render_template('login.html', error='Invalid username or password')
    
    return render_template('login.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        print(f"DEBUG: Admin login attempt - Username: '{username}', Password provided: {'Yes' if password else 'No'}")
        
        # Simple hardcoded admin login for testing
        if username == 'admin' and password == 'admin123':
            print("DEBUG: Admin credentials matched!")
            # Create a simple admin user object
            class SimpleAdmin:
                def __init__(self):
                    self.id = 1
                    self.username = 'admin'
                    self.full_name = 'System Administrator'
                    self.role = 'admin'
                    self.is_active = True
                
                def is_admin(self):
                    return True
                
                def check_password(self, pwd):
                    return pwd == 'admin123'
                
                def get_id(self):
                    return str(self.id)
                
                def is_authenticated(self):
                    return True
                
                def is_active(self):
                    return True
            
            admin_user = SimpleAdmin()
            login_user(admin_user)
            flash('Welcome Admin!', 'success')
            print("DEBUG: Admin logged in successfully, redirecting to dashboard")
            return redirect(url_for('admin_dashboard'))
        else:
            print(f"DEBUG: Admin credentials failed - Username: '{username}', Password: '{password}'")
            flash('Invalid admin credentials!', 'error')
            return render_template('admin_login.html', error='Invalid credentials')
    
    return render_template('admin_login.html')

@app.route('/logout')
@login_required
def logout():
    """Handle user logout."""
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('landing'))

@app.route('/dashboard')
@login_required
def dashboard():
    """The AI Analysis Dashboard triggered by the 'switch'."""
    return render_template('dashboard_with_sidebar.html')

@app.route('/sleep-analysis')
@login_required
def sleep_analysis():
    """Sleep Analysis Page"""
    return render_template('sleep_analysis.html')

@app.route('/doctors-consultation')
@login_required
def doctors_consultation():
    """Doctors Consultation Page"""
    return render_template('doctors_consultation.html')

@app.route('/ai-chatbot')
@login_required
def ai_chatbot():
    """AI Chatbot Page"""
    return render_template('ai_chatbot.html')

@app.route('/sleep-videos')
@login_required
def sleep_videos():
    """Sleep Videos Page"""
    return render_template('sleep_videos.html')

@app.route('/stress-prediction')
@login_required
def stress_prediction():
    """Stress Prediction Page"""
    return render_template('stress_prediction.html')

@app.route('/profile')
@login_required
def profile():
    """User Profile Page"""
    return render_template('profile.html')

# --- ADMIN ROUTES ---

@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard with analytics."""
    
    # Return basic dashboard with static data
    return render_template('admin_dashboard_basic.html')

# TEMPORARY: Direct admin access for testing
@app.route('/admin/test')
def test_admin():
    """Temporary test route to access admin dashboard without login."""
    # Create a simple admin user object
    class SimpleAdmin:
        def __init__(self):
            self.id = 1
            self.username = 'admin'
            self.full_name = 'System Administrator'
            self.role = 'admin'
            self.is_active = True
        
        def is_admin(self):
            return True
        
        def check_password(self, pwd):
            return pwd == 'admin123'
        
        def get_id(self):
            return str(self.id)
        
        def is_authenticated(self):
            return True
        
        def is_active(self):
            return True
    
    admin_user = SimpleAdmin()
    login_user(admin_user)
    return redirect(url_for('admin_dashboard'))

# --- PDF REPORT ROUTES ---

@app.route('/download/my-report')
@login_required
def download_my_report():
    """Download current user's analysis report as PDF."""
    try:
        # Get user's analyses
        user_analyses = UserAnalysis.query.filter_by(user_id=current_user.id).all()
        
        # Generate PDF
        pdf_buffer = pdf_generator.generate_user_report(
            user_data={
                'full_name': current_user.full_name,
                'username': current_user.username,
                'email': current_user.email,
                'role': current_user.role
            },
            analyses=user_analyses
        )
        
        # Create response
        response = make_response(pdf_buffer.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=wellness_report_{current_user.username}_{datetime.now().strftime("%Y%m%d")}.pdf'
        
        return response
        
    except Exception as e:
        print(f"PDF generation error: {e}")
        flash('Error generating report. Please try again.', 'error')
        return redirect(url_for('dashboard'))

@app.route('/download/admin-report')
def download_admin_report():
    """Download admin report with all users who did analysis."""
    try:
        # Get all analyses with user info
        all_analyses = UserAnalysis.query.all()
        all_users_data = []
        
        for analysis in all_analyses:
            try:
                # Create user data manually without to_dict()
                user_data = {
                    'id': analysis.id,
                    'user_id': analysis.user_id,
                    'username': 'Anonymous',  # Default value
                    'full_name': 'Anonymous User',  # Default value
                    'age': analysis.age,
                    'sleep_hours': analysis.sleep_hours,
                    'sleep_quality': analysis.sleep_quality,
                    'stress_level': analysis.stress_level,
                    'disorder': analysis.determine_sleep_disorder(),
                    'risk_level': analysis.determine_risk_level(),
                    'created_at': analysis.created_at.isoformat() if analysis.created_at else None
                }
                
                # Try to get user info if available
                if analysis.user_id and hasattr(analysis, 'user') and analysis.user:
                    user_data['username'] = analysis.user.username if analysis.user.username else 'Anonymous'
                    user_data['full_name'] = analysis.user.full_name if analysis.user.full_name else 'Anonymous User'
                
                all_users_data.append(user_data)
                
            except Exception as e:
                print(f"Error processing analysis {analysis.id}: {e}")
                # Add minimal data even if there's an error
                all_users_data.append({
                    'id': analysis.id,
                    'user_id': analysis.user_id,
                    'username': 'Anonymous',
                    'full_name': 'Anonymous User',
                    'age': analysis.age,
                    'sleep_hours': analysis.sleep_hours,
                    'sleep_quality': analysis.sleep_quality,
                    'stress_level': analysis.stress_level,
                    'disorder': 'Unknown',
                    'risk_level': 'Unknown',
                    'created_at': analysis.created_at.isoformat() if analysis.created_at else None
                })
                continue
        
        print(f"Found {len(all_users_data)} user analyses for admin report")
        
        # Generate CSV report (more reliable than PDF)
        return create_simple_admin_report(all_users_data)
        
    except Exception as e:
        print(f"Admin report generation error: {e}")
        flash('Error generating admin report. Please try again.', 'error')
        return redirect(url_for('admin_dashboard'))

def create_simple_admin_report(users_data):
    """Create a simple text report as fallback."""
    from io import StringIO
    import csv
    
    output = StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Username', 'Full Name', 'Age', 'Sleep Hours', 'Sleep Quality', 'Stress Level', 'Sleep Disorder', 'Risk Level', 'Date'])
    
    # Write user data
    for user in users_data:
        writer.writerow([
            user.get('username', 'N/A'),
            user.get('full_name', 'N/A'),
            user.get('age', 'N/A'),
            user.get('sleep_hours', 'N/A'),
            user.get('sleep_quality', 'N/A'),
            user.get('stress_level', 'N/A'),
            user.get('disorder', 'N/A'),
            user.get('risk_level', 'N/A'),
            user.get('created_at', 'N/A')
        ])
    
    # Create response
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=admin_users_report_{datetime.now().strftime("%Y%m%d")}.csv'
    
    return response

# --- API ROUTES ---

@app.route('/api/analysis', methods=['POST'])
@login_required
def submit_analysis():
    """API endpoint to submit user analysis data."""
    try:
        data = request.get_json()
        
        # Create new analysis record
        analysis = UserAnalysis(
            user_id=current_user.id,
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

# --- LEGACY ROUTES (for compatibility) ---

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Collect all inputs from form
        form_keys = ['age', 'sleep_dur', 'activity', 'bmi', 'caffeine', 'screen', 'quality', 'latency', 'waso']
        input_data = [float(request.form[k]) for k in form_keys]
        
        # ML Prediction or fallback
        if model is not None:
            code = int(model.predict([np.array(input_data)])[0])
        else:
            # Fallback: simple rule-based prediction
            age, sleep_dur, activity, bmi, caffeine, screen, quality, latency, waso = input_data
            
            # Simple scoring system
            score = 0
            if sleep_dur < 7: score += 1
            if quality < 5: score += 1
            if caffeine > 2: score += 1
            if screen > 6: score += 1
            if latency > 30: score += 1
            
            code = min(2, score)  # 0, 1, or 2
            
        status, advice, docs = get_analysis_details(code)
        
        return render_template('index.html', result=status, recommendation=advice, doctors=docs)
    except Exception as e:
        return render_template('index.html', result=f"Calculation Error: {e}")

@app.route('/chat', methods=['POST'])
def chat():
    try:
        user_data = request.get_json()
        user_message = user_data.get("message")
        
        if not user_message or not user_message.strip():
            return jsonify({"reply": "Please provide a message to chat with me."})
        
        # Smart health-based responses when AI is unavailable
        import re
        import random
        
        # Generate contextual health responses based on keywords
        message_lower = user_message.lower()
        
        # Sleep-related responses
        if any(word in message_lower for word in ['sleep', 'sleeping', 'insomnia', 'tired', 'bedtime', 'wake up']):
            sleep_responses = [
                "Good sleep is essential for health! Aim for 7-9 hours of quality sleep. Try maintaining a consistent sleep schedule, even on weekends.",
                "For better sleep, create a relaxing bedtime routine. Avoid screens 1 hour before bed and keep your room cool, dark, and quiet.",
                "Sleep hygiene is key! Consider reducing caffeine after 2 PM, getting some morning sunlight exposure, and avoiding heavy meals before bedtime.",
                "I recommend the 10-3-2-1 rule: 10 hours before bed no caffeine, 3 hours before bed no food, 2 hours before bed no work, and 1 hour before bed no screens."
            ]
            return jsonify({"reply": random.choice(sleep_responses)})
        
        # Stress-related responses
        elif any(word in message_lower for word in ['stress', 'anxious', 'worried', 'overwhelmed', 'relax']):
            stress_responses = [
                "Stress management is important! Try deep breathing exercises: inhale for 4 seconds, hold for 7, exhale for 8. This can quickly calm your nervous system.",
                "Regular exercise is a great stress reducer! Even 10 minutes of walking can boost your mood and reduce anxiety levels.",
                "Consider mindfulness or meditation. Apps like Calm or Headspace offer guided sessions that can help manage stress effectively.",
                "Don't forget to take breaks! The 5-5-5 rule works well: 5 minutes of work, 5 minutes of break, repeated throughout the day."
            ]
            return jsonify({"reply": random.choice(stress_responses)})
        
        # Default response
        default_responses = [
            "I'm here to support your health and wellness journey! While my AI services are temporarily unavailable, I can still offer helpful advice on sleep, stress management, exercise, and healthy living.",
            "Thanks for your message! I'm currently experiencing some technical difficulties, but I'm still here to help. What health topic would you like to discuss?",
            "I appreciate you reaching out! Even without my full AI capabilities, I can provide valuable health guidance. Ask me about sleep, stress, exercise, or nutrition!",
            "Your health matters to me! While I'm having some connectivity issues, I can still offer support for your wellness goals. What would you like to work on?"
        ]
        
        return jsonify({"reply": random.choice(default_responses)})
        
    except Exception as e:
        print(f"Chatbot Error: {e}")
        return jsonify({"reply": "I'm experiencing technical difficulties, but I'm still here to help with your health and wellness questions!"})

if __name__ == "__main__":
    # Create database tables
    with app.app_context():
        db.create_all()
    
    app.run(debug=True)
