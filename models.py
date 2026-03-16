from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    date_of_birth = db.Column(db.String(20), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    role = db.Column(db.String(20), default='user')  # admin, user
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with user analyses
    analyses = db.relationship('UserAnalysis', backref='user', lazy=True)
    
    def set_password(self, password):
        """Set password hash."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash."""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
    
    def __repr__(self):
        return f'<User {self.username}>'

class UserAnalysis(db.Model):
    __tablename__ = 'user_analysis'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    age = db.Column(db.Integer, nullable=False)
    sleep_hours = db.Column(db.Float, nullable=False)
    sleep_quality = db.Column(db.Integer, nullable=False)  # 1-10 scale
    stress_level = db.Column(db.String(20), nullable=False)  # Low, Medium, High
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def determine_sleep_disorder(self):
        """Determine potential sleep disorder based on metrics."""
        if self.sleep_quality <= 3 and self.sleep_hours < 6:
            return "Severe Insomnia"
        elif self.sleep_quality <= 4 and self.sleep_hours < 7:
            return "Mild Insomnia"
        elif self.sleep_quality <= 5 and self.stress_level == "High":
            return "Stress-Related Insomnia"
        elif self.sleep_hours < 5:
            return "Chronic Sleep Deprivation"
        elif self.sleep_quality >= 8 and self.sleep_hours > 9:
            return "Hypersomnia"
        elif self.sleep_quality <= 6:
            return "Poor Sleep Quality"
        else:
            return "Normal Sleep Pattern"
    
    def determine_risk_level(self):
        """Determine overall risk level."""
        risk_score = 0
        
        # Sleep quality risk
        if self.sleep_quality <= 3:
            risk_score += 3
        elif self.sleep_quality <= 5:
            risk_score += 2
        elif self.sleep_quality <= 7:
            risk_score += 1
        
        # Sleep hours risk
        if self.sleep_hours < 5:
            risk_score += 3
        elif self.sleep_hours < 6:
            risk_score += 2
        elif self.sleep_hours < 7:
            risk_score += 1
        
        # Stress level risk
        if self.stress_level == "High":
            risk_score += 2
        elif self.stress_level == "Medium":
            risk_score += 1
        
        if risk_score >= 6:
            return "High"
        elif risk_score >= 3:
            return "Medium"
        else:
            return "Low"
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else 'Anonymous',
            'full_name': self.user.full_name if self.user else 'Anonymous User',
            'age': self.age,
            'sleep_hours': self.sleep_hours,
            'sleep_quality': self.sleep_quality,
            'stress_level': self.stress_level,
            'disorder': self.determine_sleep_disorder(),
            'risk_level': self.determine_risk_level(),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Appointment(db.Model):
    __tablename__ = 'appointments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    patient_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    doctor_name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    appointment_date = db.Column(db.String(20), nullable=False)
    appointment_time = db.Column(db.String(20), nullable=False)
    reason = db.Column(db.Text, nullable=False)
    mode = db.Column(db.String(20), nullable=False) # Online / Offline
    status = db.Column(db.String(20), default='Pending') # Pending / Confirmed / Cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to user
    user = db.relationship('User', backref=db.backref('appointments', lazy=True))
    
    def __repr__(self):
        return f'<Appointment {self.id} - {self.patient_name} with {self.doctor_name}>'

class Doctor(db.Model):
    __tablename__ = 'doctors'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    available_online = db.Column(db.Boolean, default=True)
    available_offline = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Doctor {self.name} - {self.specialization}>'
