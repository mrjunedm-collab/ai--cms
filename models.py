from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    role = db.Column(db.String(20), default="user")  # admin, staff, student
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    phone = db.Column(db.String(20))
    department = db.Column(db.String(100))  # For staff assignment
    is_active = db.Column(db.Boolean, default=True)  # For staff availability
    firebase_token = db.Column(db.String(500))  # For Firebase notifications

class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    user_name = db.Column(db.String(100), nullable=False)  # Kept for admin reference
    email = db.Column(db.String(100), nullable=False)  # Kept for admin reference
    topic = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    
    # AI Classification Fields
    category = db.Column(db.String(50), nullable=False)  # Teaching, Event, Laboratory
    ai_confidence = db.Column(db.Float, default=0.0)
    ai_keywords = db.Column(db.String(500))  # Keywords detected by AI
    
    # Staff Assignment Fields
    assigned_staff_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    priority = db.Column(db.String(20), default="Medium")  # Low, Medium, High
    status = db.Column(db.String(50), default="Pending")  # Pending, Processing, Resolved
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)
    
    # Admin Fields
    admin_notes = db.Column(db.Text)
    admin_response = db.Column(db.Text)  # Response to student
    
    # Privacy Protection
    is_anonymous = db.Column(db.Boolean, default=False)  # Student can choose anonymity
    
    # Relationships
    user = db.relationship('User', backref=db.backref('student_complaints', lazy=True), foreign_keys=[user_id])
    assigned_staff = db.relationship('User', backref=db.backref('assigned_complaints', lazy=True), foreign_keys=[assigned_staff_id])

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    complaint_id = db.Column(db.Integer, db.ForeignKey('complaint.id'))
    message = db.Column(db.String(500), nullable=False)
    type = db.Column(db.String(50), default="status_update")  # new_complaint, status_update, resolved, assigned
    read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Firebase Integration
    firebase_token = db.Column(db.String(500))  # FCM token for push notifications
    sent_via_firebase = db.Column(db.Boolean, default=False)
    
    # Relationships
    user = db.relationship('User', backref=db.backref('user_notifications', lazy=True))
    complaint = db.relationship('Complaint', backref=db.backref('complaint_notifications', lazy=True))

class StaffDepartment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # Teaching, Event, Laboratory
    description = db.Column(db.Text)
    keywords = db.Column(db.Text)  # Comma-separated keywords for AI routing
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AIModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    model_name = db.Column(db.String(100), nullable=False)
    version = db.Column(db.String(20), nullable=False)
    accuracy = db.Column(db.Float, default=0.0)
    training_data_size = db.Column(db.Integer, default=0)
    last_trained = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    model_file_path = db.Column(db.String(500))  # Path to saved model