from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    email = db.Column(db.String(120), index=True, unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    
    # Personal information
    age = db.Column(db.Integer)
    sex = db.Column(db.Integer)  # 1 for male, 0 for female
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    weight = db.Column(db.Float)
    height = db.Column(db.Float)
    
    # Health information
    family_history = db.Column(db.Boolean, default=False)
    eating_habits = db.Column(db.String(50))
    physical_activity = db.Column(db.String(50))
    tobacco_use = db.Column(db.Boolean, default=False)
    alcohol_use = db.Column(db.String(20))
    preexisting_conditions = db.Column(db.Text)
    medications = db.Column(db.Text)
    
    # Relationships
    results = db.relationship('Result', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def __init__(self, **kwargs):
        super(User, self).__init__(**kwargs)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_bmi(self):
        if self.weight and self.height:
            height_m = self.height / 100  # Convert cm to meters
            return round(self.weight / (height_m ** 2), 2)
        return None
    
    def __repr__(self):
        return f'<User {self.username}>'

class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    
    # Risk assessment results
    risk_percentage = db.Column(db.Float, nullable=False)
    risk_category = db.Column(db.String(20))  # baixo, moderado, alto
    feedback = db.Column(db.Text)
    
    # Questionnaire data
    chest_pain_type = db.Column(db.Integer)
    resting_bp = db.Column(db.Integer)
    cholesterol = db.Column(db.Integer)
    fasting_blood_sugar = db.Column(db.Integer)
    resting_ecg = db.Column(db.Integer)
    max_heart_rate = db.Column(db.Integer)
    exercise_angina = db.Column(db.Integer)
    st_depression = db.Column(db.Float)
    st_slope = db.Column(db.Integer)
    major_vessels = db.Column(db.Integer)
    thalassemia = db.Column(db.Integer)
    
    # Additional information
    symptoms = db.Column(db.Text)
    habits = db.Column(db.Text)
    environmental_factors = db.Column(db.String(200))
    
    def __init__(self, **kwargs):
        super(Result, self).__init__(**kwargs)
    
    def __repr__(self):
        return f'<Result {self.id}: {self.risk_percentage}% risk>'
