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
from models import db, User, UserAnalysis, Appointment, Doctor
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
                return redirect(url_for('dashboard'))
            else:
                return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid username or password')
    
    return render_template('login.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Check credentials against database
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password) and user.is_admin():
            login_user(user)
            flash('Welcome Admin!', 'success')
            return redirect(url_for('dashboard'))
        else:
            return render_template('admin_login.html', error='Invalid admin credentials')
    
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


@app.route('/doctors-consultation')
@login_required
def doctors_consultation():
    """Doctors Consultation Page"""
    # Seed default doctors if the table is empty
    if Doctor.query.count() == 0:
        defaults = [
            Doctor(name='Dr. R. Nair', specialization='Neurologist',
                   description='Specializes in sleep disorders and neurological conditions affecting sleep patterns.'),
            Doctor(name='Dr. Sarah Johnson', specialization='Sleep Specialist',
                   description='Expert in sleep medicine and therapy for various sleep disorders.'),
            Doctor(name='Dr. Michael Chen', specialization='Psychologist',
                   description='Specializes in stress management and mental health affecting sleep quality.'),
        ]
        db.session.bulk_save_objects(defaults)
        db.session.commit()

    doctors = Doctor.query.order_by(Doctor.created_at.asc()).all()
    appointments = Appointment.query.filter_by(user_id=current_user.id).order_by(Appointment.created_at.desc()).all()
    return render_template('doctors_consultation.html', appointments=appointments, doctors=doctors)

# ---------- ADMIN: Manage Doctors ----------
@app.route('/admin/manage-doctors')
@login_required
@admin_required
def manage_doctors():
    """Admin page to view, add, edit, delete doctors."""
    doctors = Doctor.query.order_by(Doctor.created_at.desc()).all()
    return render_template('manage_doctors.html', doctors=doctors)

@app.route('/admin/manage-doctors/add', methods=['POST'])
@login_required
@admin_required
def add_doctor():
    name = request.form.get('name', '').strip()
    specialization = request.form.get('specialization', '').strip()
    description = request.form.get('description', '').strip()
    available_online = bool(request.form.get('available_online'))
    available_offline = bool(request.form.get('available_offline'))
    if not name or not specialization:
        flash('Doctor name and specialization are required.', 'error')
        return redirect(url_for('manage_doctors'))
    doctor = Doctor(name=name, specialization=specialization, description=description,
                    available_online=available_online, available_offline=available_offline)
    db.session.add(doctor)
    db.session.commit()
    flash(f'Doctor "{name}" added successfully.', 'success')
    return redirect(url_for('manage_doctors'))

@app.route('/admin/manage-doctors/edit/<int:doctor_id>', methods=['POST'])
@login_required
@admin_required
def edit_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    doctor.name = request.form.get('name', doctor.name).strip()
    doctor.specialization = request.form.get('specialization', doctor.specialization).strip()
    doctor.description = request.form.get('description', '').strip()
    doctor.available_online = bool(request.form.get('available_online'))
    doctor.available_offline = bool(request.form.get('available_offline'))
    db.session.commit()
    flash(f'Doctor "{doctor.name}" updated successfully.', 'success')
    return redirect(url_for('manage_doctors'))

@app.route('/admin/manage-doctors/delete/<int:doctor_id>', methods=['POST'])
@login_required
@admin_required
def delete_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    name = doctor.name
    db.session.delete(doctor)
    db.session.commit()
    flash(f'Doctor "{name}" deleted.', 'success')
    return redirect(url_for('manage_doctors'))

@app.route('/book_appointment', methods=['POST'])
@login_required
def book_appointment():
    try:
        new_appointment = Appointment(
            user_id=current_user.id,
            patient_name=request.form.get('patient_name'),
            email=request.form.get('email'),
            phone=request.form.get('phone'),
            doctor_name=request.form.get('doctor_name'),
            specialization=request.form.get('specialization'),
            appointment_date=request.form.get('appointment_date'),
            appointment_time=request.form.get('appointment_time'),
            reason=request.form.get('reason'),
            mode=request.form.get('mode'),
            status='Pending'
        )
        db.session.add(new_appointment)
        db.session.commit()
        flash('Your appointment request has been submitted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred: {e}', 'error')
    
    return redirect(url_for('doctors_consultation'))

@app.route('/cancel_appointment/<int:appointment_id>', methods=['POST'])
@login_required
def cancel_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    if appointment.user_id != current_user.id:
        flash('Unauthorized to cancel this appointment.', 'error')
        return redirect(url_for('doctors_consultation'))
    
    try:
        appointment.status = 'Cancelled'
        db.session.commit()
        flash('Appointment cancelled successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error cancelling appointment: {e}', 'error')
        
    return redirect(url_for('doctors_consultation'))

@app.route('/ai-chatbot')
@login_required
def ai_chatbot():
    """AI Chatbot Page"""
    return render_template('ai_chatbot.html')


@app.route('/stress-prediction')
@login_required
def stress_prediction():
    """Stress Relief / Wellness Support Page"""
    return render_template('stress_relief.html')

@app.route('/profile')
@login_required
def profile():
    """User Profile Page"""
    return render_template('profile.html')

@app.route('/edit-profile', methods=['POST'])
@login_required
def edit_profile():
    try:
        current_user.full_name = request.form.get('full_name', current_user.full_name)
        current_user.email = request.form.get('email', current_user.email)
        current_user.phone = request.form.get('phone', current_user.phone)
        current_user.date_of_birth = request.form.get('date_of_birth', current_user.date_of_birth)
        current_user.bio = request.form.get('bio', current_user.bio)
        
        db.session.commit()
        flash('Profile updated successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred while updating profile: {e}', 'error')
        
    return redirect(url_for('profile'))

@app.route('/change-password', methods=['POST'])
@login_required
def change_password():
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if not current_user.check_password(current_password):
        flash('Current password is incorrect.', 'error')
        return redirect(url_for('profile'))
        
    if new_password != confirm_password:
        flash('New passwords do not match.', 'error')
        return redirect(url_for('profile'))
        
    if len(new_password) < 8:
        flash('New password must be at least 8 characters long.', 'error')
        return redirect(url_for('profile'))
        
    try:
        current_user.set_password(new_password)
        db.session.commit()
        flash('Password changed successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred while changing password: {e}', 'error')
        
    return redirect(url_for('profile'))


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
        flash(f'Error generating PDF: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route('/download/current-report', methods=['POST'])
@login_required
def download_current_report():
    """Download the current analysis results as PDF."""
    try:
        user_data = {
            'full_name': current_user.full_name,
            'username': current_user.username,
            'email': current_user.email
        }
        
        current_analysis = {
            'inputs': {
                'age': request.form.get('age'),
                'bmi': request.form.get('bmi'),
                'sleep_dur': request.form.get('sleep_dur'),
                'quality': request.form.get('quality'),
                'activity': request.form.get('activity'),
                'screen': request.form.get('screen'),
                'caffeine': request.form.get('caffeine')
            },
            'stress_result': request.form.get('stress_result'),
            'sleep_disorder': request.form.get('sleep_disorder'),
            'insight': request.form.get('insight'),
            # request.form.getlist collects multiple identical hidden fields into a list
            'tips': request.form.getlist('tips'),
            'medical_msg': request.form.get('medical_msg')
        }
        
        pdf_buffer = pdf_generator.generate_single_analysis_report(user_data, current_analysis)
        
        response = make_response(pdf_buffer.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=wellness_analysis_{datetime.now().strftime("%Y%m%d_%H%M")}.pdf'
        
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
        return redirect(url_for('dashboard'))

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
        
        age, sleep_dur, activity, bmi, caffeine, screen, quality, latency, waso = input_data

        # ML Prediction or fallback for Stress
        if model is not None:
            code = int(model.predict([np.array(input_data)])[0])
        else:
            # Fallback: simple rule-based stress prediction
            score = 0
            if sleep_dur < 7: score += 1
            if quality < 5: score += 1
            if caffeine > 2: score += 1
            if screen > 6: score += 1
            if latency > 30: score += 1
            code = min(2, score)  # 0, 1, or 2
            
        status, default_advice, docs = get_analysis_details(code)
        
        # New: Sleep Disorder Heuristic Logic
        snoring = request.form.get('snoring', 'No')
        tired = request.form.get('tired', 'No')
        awakenings = request.form.get('awakenings', 'No')
        
        sleep_disorder = "Normal Sleep Pattern"
        if snoring == 'Yes' and tired == 'Yes':
            sleep_disorder = "Sleep Apnea"
        elif latency > 40 or waso > 60 or awakenings == 'Yes' or quality <= 4:
            sleep_disorder = "Insomnia"
        elif sleep_dur < 6:
            sleep_disorder = "Sleep Deprivation"
            
        # Refined Explanation and Tips
        insight = default_advice
        tips = []
        
        if sleep_disorder == "Sleep Apnea":
            insight = "Your symptoms of heavy snoring and daytime tiredness strongly suggest possible Sleep Apnea. It is highly recommended to seek a medical diagnosis."
            tips = ["Sleep on your side instead of your back", "Elevate your head while sleeping", "Consult a sleep specialist"]
        elif sleep_disorder == "Insomnia":
            insight = "Your sleep pattern shows difficulty falling asleep or frequent awakenings, which are classical signs of Insomnia."
            tips = ["Maintain a strict bedtime routine", "Limit screen time 1 hour before bed", "Try mindfulness or reading before sleep"]
        elif sleep_disorder == "Sleep Deprivation":
            insight = "You are currently not getting enough total hours of rest, which can compound stress and fatigue."
            tips = ["Gradually shift your bedtime 15 minutes earlier", "Avoid caffeine after 2 PM", "Ensure your bedroom is completely dark"]
        else:
            insight = "You are maintaining a healthy, normal sleep pattern. Continue your current habits!"
            tips = ["Keep consistency with your wake times", "Maintain moderate daily exercise", "Stay hydrated"]

        # If stress is high, prepend a stress tip
        if "High" in status or code == 2:
            insight = "Warning: High stress indicators detected. " + insight
            tips.insert(0, "Incorporate 10 minutes of deep breathing exercises daily")

        # Medical Guidance Logic
        medical_msg = ""
        suggested_docs = []

        if sleep_disorder in ["Insomnia", "Sleep Apnea"]:
            medical_msg = "Possible sleep disorder detected. A sleep specialist consultation may be helpful."
            suggested_docs = ["Dr. Revathi – Sleep Specialist", "Dr. Arun Kumar – Neurologist", "Dr. Neha Menon – Pulmonologist"]
        elif "High" in status or code == 2:
            medical_msg = "High stress levels detected. Professional mental health consultation with our psychologist is recommended."
            suggested_docs = ["Dr. Arun Kumar – Neurologist"]
        elif "Medium" in status or "Fair" in status or code == 1 or sleep_disorder == "Sleep Deprivation":
            medical_msg = "If these symptoms continue, you may consider consulting a general physician."
            suggested_docs = ["Dr. Revathi – Sleep Specialist"]
        else:
            medical_msg = "No medical consultation is currently required. Continue maintaining your healthy habits."
            suggested_docs = []

        return render_template(
            'dashboard_with_sidebar.html', 
            stress_result=status, 
            sleep_disorder=sleep_disorder,
            insight=insight,
            tips=tips,
            medical_msg=medical_msg,
            doctors=suggested_docs
        )
    except Exception as e:
        return render_template('dashboard_with_sidebar.html', error_msg=f"Calculation Error: {e}")

@app.route('/chat', methods=['POST'])
@login_required
def chat():
    try:
        user_data = request.get_json()
        user_message = user_data.get("message")
        
        if not user_message or not user_message.strip():
            return jsonify({"reply": "Please provide a message to chat with me."})
        
        # --- PHASE 1: TRY GEMINI AI ---
        if client:
            try:
                system_prompt = (
                    "You are HealthAI Assistant, a premium health and wellness companion. "
                    "Your goal is to provide helpful, supportive, and science-backed advice on sleep, "
                    "stress management, exercise, and healthy living. "
                    "Keep your responses concise, professional, and empathetic. "
                    "If a user asks for medical diagnosis, kindly suggest consulting a professional. "
                    "User says: "
                )

                response = client.models.generate_content(
                    model="gemini-1.5-flash",
                    contents=system_prompt + user_message
                )
                
                if response and response.text:
                    return jsonify({"reply": response.text.strip()})
            except Exception as api_err:
                print(f"Gemini API Call Failed: {api_err}")
                # Fall through to Phase 2

        # --- PHASE 2: SMART LOCAL FALLBACK (The "Brain") ---
        import random
        msg = user_message.lower()
        
        # Sleep Context
        if any(w in msg for w in ['sleep', 'insomnia', 'tired', 'wake', 'bed', 'rest']):
            responses = [
                "For better sleep, I recommend the **10-3-2-1 rule**: 10 hours before bed no caffeine, 3 hours before bed no food, 2 hours before bed no work, and 1 hour before bed no screens.",
                "Consistency is key! Try to wake up and go to bed at the same time every day, even on weekends, to stabilize your internal clock.",
                "Your bedroom environment matters. Ensure it's cool (around 18°C), dark, and quiet for the best restorative sleep.",
                "If you can't fall asleep after 20 minutes, get out of bed, do something relaxing in dim light, and only return when you feel sleepy."
            ]
            return jsonify({"reply": random.choice(responses)})

        # Stress Context
        elif any(w in msg for w in ['stress', 'anxious', 'worry', 'relax', 'panic', 'tension']):
            responses = [
                "When feeling overwhelmed, try the **Box Breathing** technique: Inhale for 4s, hold for 4s, exhale for 4s, and hold for 4s. Repeat 4 times.",
                "Physical activity is a powerful stress-buster. Even a 10-minute walk can help clear your mind and lower cortisol levels.",
                "Try grounding yourself with the **5-4-3-2-1 technique**: Acknowledge 5 things you see, 4 you can touch, 3 you hear, 2 you smell, and 1 you taste.",
                "Journaling your thoughts for just 5 minutes can help externalize stress and provide a fresh perspective on what's bothering you."
            ]
            return jsonify({"reply": random.choice(responses)})

        # Exercise/Nutrition Context
        elif any(w in msg for w in ['exercise', 'workout', 'diet', 'food', 'eat', 'fitness', 'weight']):
            responses = [
                "Movement is medicine! Aim for at least 30 minutes of moderate activity most days. Even small bursts of movement throughout the day add up.",
                "Focus on whole, unprocessed foods. Hydration is also vital—try to drink at least 2-3 liters of water daily for optimal energy.",
                "For sustained energy, pair complex carbohydrates with protein and healthy fats in your meals.",
                "Don't forget recovery! Muscles grow and repair while you rest, so ensure you're giving yourself enough downtime between intense workouts."
            ]
            return jsonify({"reply": random.choice(responses)})

        # General Greeting / Default
        greetings = ["hello", "hi", "hey", "who are you", "help"]
        if any(w in msg for w in greetings):
            return jsonify({"reply": "Hello! I'm your HealthAI Assistant. I can help you with advice on **sleep hygiene**, **stress management**, **exercise routines**, and **nutrition**. What's on your mind today?"})

        return jsonify({"reply": "I'm here to support your wellness journey! I can provide expert guidance on sleep, stress, and physical health. Feel free to ask me anything about these topics."})
        
    except Exception as e:
        print(f"Chatbot Error: {e}")
        return jsonify({"reply": "I'm here to help! While I finalize my latest brain update, I can still provide expert wellness advice. What health topic shall we discuss?"})

if __name__ == "__main__":
    # Create database tables
    with app.app_context():
        db.create_all()
    
    app.run(debug=True)
