from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

db = SQLAlchemy()

class Therapist(db.Model):
    __tablename__ = 'therapists'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    workplace = db.Column(db.String(200), nullable=False)
    address = db.Column(db.Text, nullable=False)
    
    # Document verification fields
    university_certificate = db.Column(db.String(255), nullable=True)  # File path
    national_id = db.Column(db.String(255), nullable=True)  # File path
    verification_status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    sessions = db.relationship('Session', backref='therapist', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'full_name': self.full_name,
            'phone': self.phone,
            'workplace': self.workplace,
            'address': self.address,
            'verification_status': self.verification_status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Session(db.Model):
    __tablename__ = 'sessions'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_code = db.Column(db.String(20), unique=True, nullable=False)
    therapist_id = db.Column(db.String(36), db.ForeignKey('therapists.id'), nullable=False)
    
    # Patient information (collected during session)
    patient_name = db.Column(db.String(100), nullable=True)
    patient_age = db.Column(db.Integer, nullable=True)
    
    # Session data
    conversation_transcript = db.Column(db.Text, nullable=True)  # Text only, no audio/video
    session_status = db.Column(db.String(20), default='active')  # active, completed, cancelled
    
    # AI Analysis results
    initial_impressions = db.Column(db.Text, nullable=True)
    dsm_classification = db.Column(db.String(50), nullable=True)
    risk_level = db.Column(db.String(20), nullable=True)  # low, medium, high
    recommended_actions = db.Column(db.Text, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'session_code': self.session_code,
            'therapist_id': self.therapist_id,
            'patient_name': self.patient_name,
            'patient_age': self.patient_age,
            'conversation_transcript': self.conversation_transcript,
            'session_status': self.session_status,
            'initial_impressions': self.initial_impressions,
            'dsm_classification': self.dsm_classification,
            'risk_level': self.risk_level,
            'recommended_actions': self.recommended_actions,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }

class DSMCriteria(db.Model):
    __tablename__ = 'dsm_criteria'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    disorder_code = db.Column(db.String(20), nullable=False)  # e.g., "F41.1"
    disorder_name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    criteria_text = db.Column(db.Text, nullable=False)
    keywords = db.Column(db.Text, nullable=True)  # JSON array of keywords
    severity_indicators = db.Column(db.Text, nullable=True)  # JSON object
    
    # Version control for DSM updates
    version = db.Column(db.String(10), default='DSM-5-TR')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'disorder_code': self.disorder_code,
            'disorder_name': self.disorder_name,
            'category': self.category,
            'criteria_text': self.criteria_text,
            'keywords': self.keywords,
            'severity_indicators': self.severity_indicators,
            'version': self.version,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
