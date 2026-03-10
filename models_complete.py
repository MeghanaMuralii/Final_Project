from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """User model for authentication and user management."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='user', nullable=False)  # 'admin' or 'user'
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with analyses
    analyses = db.relationship('UserAnalysis', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Set password hash."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash."""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """Check if user is admin."""
        return self.role == 'admin'
    
    def get_id(self):
        """Return user ID for Flask-Login."""
        return str(self.id)
    
    def is_authenticated(self):
        """Return True if user is authenticated."""
        return True
    
    def is_active(self):
        """Return True if user is active."""
        return self.is_active
    
    def __repr__(self):
        return f'<User {self.username}>'

class UserAnalysis(db.Model):
    """User analysis model for storing health analysis results."""
    __tablename__ = 'user_analysis'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    sleep_hours = db.Column(db.Float, nullable=False)
    sleep_quality = db.Column(db.Integer, nullable=False)  # 1-10 scale
    stress_level = db.Column(db.String(20), nullable=False)  # 'Low', 'Medium', 'High'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Additional fields for detailed analysis
    bmi = db.Column(db.Float, nullable=True)
    caffeine = db.Column(db.Float, nullable=True)
    screen_time = db.Column(db.Float, nullable=True)
    sleep_latency = db.Column(db.Float, nullable=True)
    waso = db.Column(db.Float, nullable=True)  # Wake After Sleep Onset
    
    def determine_sleep_disorder(self):
        """Determine sleep disorder based on sleep quality and hours."""
        if self.sleep_quality <= 3 or self.sleep_hours < 6:
            return 'Insomnia'
        elif self.sleep_quality <= 5 and self.sleep_hours < 7:
            return 'Poor Sleep Pattern'
        elif self.sleep_latency > 30:
            return 'Sleep Onset Disorder'
        else:
            return 'Normal Sleep Pattern'
    
    def determine_risk_level(self):
        """Determine risk level based on stress and sleep metrics."""
        score = 0
        if self.stress_level == 'High':
            score += 2
        elif self.stress_level == 'Medium':
            score += 1
        
        if self.sleep_quality <= 4:
            score += 1
        if self.sleep_hours < 6:
            score += 1
        
        if score >= 3:
            return 'High'
        elif score >= 2:
            return 'Medium'
        else:
            return 'Low'
    
    def to_dict(self):
        """Convert analysis to dictionary for API responses."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else 'Unknown',
            'full_name': self.user.full_name if self.user else 'Unknown User',
            'email': self.user.email if self.user else 'unknown@example.com',
            'age': self.age,
            'sleep_hours': self.sleep_hours,
            'sleep_quality': self.sleep_quality,
            'stress_level': self.stress_level,
            'disorder': self.determine_sleep_disorder(),
            'risk_level': self.determine_risk_level(),
            'bmi': self.bmi,
            'caffeine': self.caffeine,
            'screen_time': self.screen_time,
            'sleep_latency': self.sleep_latency,
            'waso': self.waso,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<UserAnalysis {self.id} - User {self.user_id}>'
