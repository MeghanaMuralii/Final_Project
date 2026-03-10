from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, make_response
from flask_login import LoginManager, login_user, logout_user, current_user
from models_complete import db, User, UserAnalysis
from routes_complete import register_blueprints
from auth_decorators import admin_required, login_required_custom
import pickle
import numpy as np
from datetime import datetime, timedelta
import random

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///healthai.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    """Load user for Flask-Login."""
    return User.query.get(int(user_id))

# Register all blueprints
register_blueprints(app)

# Load ML Model (with fallback)
try:
    model = pickle.load(open('models/sleep_model.pkl', 'rb'))
    print("Sleep model loaded successfully")
except Exception as e:
    print(f"Error loading model: {e}")
    print("Using fallback prediction system...")
    model = None

def get_analysis_details(code):
    """Get analysis details based on prediction code."""
    analysis = {
        0: ("Healthy / Low Stress", "Excellent patterns! Keep maintaining this routine.", ["General Physician"]),
        1: ("Fair / Medium Stress", "Moderate stress detected. Consider reducing screen time.", ["Wellness Coach", "General Physician"]),
        2: ("Poor / High Stress", "Warning: High stress levels. Consultation recommended.", ["Dr. R. Nair (Neurologist)", "Psychologist"])
    }
    return analysis.get(code, ("Unknown", "N/A", []))

# Legacy routes for compatibility
@app.route('/predict', methods=['POST'])
def predict():
    """Legacy predict route - redirects to main predict."""
    if not current_user.is_authenticated:
        flash('Please login to perform analysis.', 'warning')
        return redirect(url_for('auth.login'))
    
    return redirect(url_for('main.predict'))

@app.route('/chat', methods=['POST'])
def chat():
    """Chatbot route."""
    try:
        user_data = request.get_json()
        user_message = user_data.get("message")
        
        if not user_message or not user_message.strip():
            return jsonify({"reply": "Please provide a message to chat with me."})
        
        # Smart health-based responses
        import re
        message_lower = user_message.lower()
        
        # Sleep-related responses
        if any(word in message_lower for word in ['sleep', 'sleeping', 'insomnia', 'tired', 'bedtime', 'wake up', 'rest', 'nap', 'drowsy', 'fatigue']):
            sleep_responses = [
                "Good sleep is essential for health! Aim for 7-9 hours of quality sleep. Try maintaining a consistent sleep schedule, even on weekends.",
                "For better sleep, create a relaxing bedtime routine. Avoid screens 1 hour before bed and keep your room cool, dark, and quiet.",
                "Sleep hygiene is key! Consider reducing caffeine after 2 PM, getting some morning sunlight exposure, and avoiding heavy meals before bedtime.",
                "I recommend the 10-3-2-1 rule: 10 hours before bed no caffeine, 3 hours before bed no food, 2 hours before bed no work, and 1 hour before bed no screens.",
                "If you're having trouble sleeping, try progressive muscle relaxation: tense each muscle group for 5 seconds, then release for 10 seconds, working from your toes to your head."
            ]
            return jsonify({"reply": random.choice(sleep_responses)})
        
        # Stress-related responses
        elif any(word in message_lower for word in ['stress', 'anxious', 'worried', 'overwhelmed', 'relax', 'anxiety', 'panic', 'calm', 'breathe']):
            stress_responses = [
                "Stress management is important! Try deep breathing exercises: inhale for 4 seconds, hold for 7, exhale for 8. This can quickly calm your nervous system.",
                "Regular exercise is a great stress reducer! Even 10 minutes of walking can boost your mood and reduce anxiety levels.",
                "Consider mindfulness or meditation. Apps like Calm or Headspace offer guided sessions that can help manage stress effectively.",
                "Progressive muscle relaxation can help - tense and release each muscle group from your toes to your head.",
                "Try the 5-4-3-2-1 grounding technique: Name 5 things you see, 4 things you can touch, 3 things you hear, 2 things you smell, and 1 thing you taste."
            ]
            return jsonify({"reply": random.choice(stress_responses)})
        
        # Exercise-related responses
        elif any(word in message_lower for word in ['exercise', 'workout', 'fitness', 'gym', 'physical activity', 'training', 'cardio', 'strength', 'running', 'walking']):
            exercise_responses = [
                "Regular exercise is crucial for both physical and mental health! Aim for at least 150 minutes of moderate activity per week.",
                "Mix cardio, strength training, and flexibility exercises for optimal health benefits. Even 30 minutes of daily walking makes a difference!",
                "Exercise can significantly improve sleep quality and reduce stress levels. Try to avoid intense workouts within 3 hours of bedtime.",
                "Find activities you enjoy - dancing, swimming, cycling, or team sports can make exercise feel less like a chore.",
                "For beginners, start with 10-15 minute walks and gradually increase duration. Consistency is more important than intensity when starting out!"
            ]
            return jsonify({"reply": random.choice(exercise_responses)})
        
        # Diet-related responses
        elif any(word in message_lower for word in ['diet', 'food', 'eat', 'nutrition', 'healthy eating', 'meal', 'protein', 'vitamins', 'water', 'hydrate']):
            diet_responses = [
                "A balanced diet rich in fruits, vegetables, whole grains, and lean proteins supports overall health and can improve sleep quality.",
                "Consider foods rich in magnesium and potassium - they can help relax muscles and improve sleep. Try bananas, almonds, and leafy greens.",
                "Avoid heavy meals, caffeine, and alcohol close to bedtime as they can disrupt sleep patterns.",
                "Stay hydrated throughout the day, but reduce fluid intake 2-3 hours before bed to prevent nighttime bathroom trips.",
                "For better sleep, try foods containing tryptophan like turkey, nuts, and seeds. They help produce melatonin, the sleep hormone."
            ]
            return jsonify({"reply": random.choice(diet_responses)})
        
        # Greeting responses
        elif any(word in message_lower for word in ['hello', 'hi', 'hey', 'good morning', 'good evening', 'greetings']):
            greetings = [
                f"Hello! I'm here to help with your health and wellness questions. What would you like to know today?",
                f"Hi there! I can provide advice on sleep, stress, exercise, and nutrition. How can I assist you?",
                f"Welcome! I'm your health assistant. Feel free to ask me anything about wellness and healthy living."
            ]
            return jsonify({"reply": random.choice(greetings)})
        
        # General health responses
        elif any(word in message_lower for word in ['health', 'wellness', 'healthy', 'lifestyle', 'habits', 'routine', 'tips', 'advice']):
            health_responses = [
                "I'm here to help with your health journey! The key areas I can assist with are sleep quality, stress management, exercise routines, and nutrition. What specific area interests you most?",
                "Good health is built on four pillars: quality sleep, stress management, regular exercise, and balanced nutrition. Which of these would you like to focus on first?",
                "Small, consistent changes lead to big health improvements! Whether it's better sleep habits, stress reduction techniques, or dietary changes, I'm here to guide you.",
                "Your health goals are achievable! I can provide personalized advice on creating healthy routines that work with your lifestyle. What's your main health concern right now?"
            ]
            return jsonify({"reply": random.choice(health_responses)})
        
        # Default response - improved without mentioning technical difficulties
        default_responses = [
            "I'm your HealthAI assistant! I can help you with sleep advice, stress management, exercise tips, and nutrition guidance. What health topic interests you?",
            "Hello! I'm here to support your wellness journey. Ask me about improving sleep quality, reducing stress, fitness tips, or healthy eating habits.",
            "I'm your dedicated health assistant! I can provide personalized advice on sleep disorders, stress reduction techniques, workout routines, and balanced nutrition.",
            "Welcome! I'm here to help you achieve better health. Feel free to ask me about sleep hygiene, stress management, exercise plans, or dietary recommendations."
        ]
        
        return jsonify({"reply": random.choice(default_responses)})
        
    except Exception as e:
        print(f"Chatbot Error: {e}")
        return jsonify({"reply": "I'm here to help with your health questions! Ask me about sleep, stress, exercise, or nutrition for personalized advice."})

# Admin login route (for direct admin access)
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        print(f"DEBUG: Admin login attempt - Username: '{username}', Password provided: {'Yes' if password else 'No'}")
        
        # Try database authentication first
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password) and user.is_admin():
            login_user(user)
            flash(f'Welcome Admin, {user.full_name}!', 'success')
            print("DEBUG: Admin logged in successfully, redirecting to dashboard")
            return redirect(url_for('admin.admin_dashboard'))
        else:
            # Fallback hardcoded admin login
            if username == 'admin' and password == 'admin123':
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
                return redirect(url_for('admin.admin_dashboard'))
            else:
                print(f"DEBUG: Admin credentials failed - Username: '{username}', Password: '{password}'")
                flash('Invalid admin credentials!', 'error')
                return render_template('admin_login.html', error='Invalid credentials')
    
    return render_template('admin_login.html')

# Quick admin access route
@app.route('/admin/test')
def test_admin():
    """Quick admin access for testing."""
    # Try database admin first
    admin_user = User.query.filter_by(username='admin').first()
    if admin_user:
        login_user(admin_user)
        return redirect(url_for('admin.admin_dashboard'))
    
    # Fallback hardcoded admin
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
    return redirect(url_for('admin.admin_dashboard'))

# Create admin user if not exists
with app.app_context():
    # Check if admin user exists
    admin_user = User.query.filter_by(username='admin').first()
    if not admin_user:
        # Create admin user
        admin = User(
            username='admin',
            email='admin@healthai.com',
            full_name='System Administrator',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Admin user created successfully!")

# Create database tables
with app.app_context():
    db.create_all()
    print("Database tables created successfully!")

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)
