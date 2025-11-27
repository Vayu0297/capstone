from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON, ARRAY

db = SQLAlchemy()

# Association table for many-to-many relationships
job_skills = db.Table('job_skills',
    db.Column('job_id', db.Integer, db.ForeignKey('job.id'), primary_key=True),
    db.Column('skill_id', db.Integer, db.ForeignKey('skill.id'), primary_key=True)
)

course_skills = db.Table('course_skills',
    db.Column('course_id', db.Integer, db.ForeignKey('course.id'), primary_key=True),
    db.Column('skill_id', db.Integer, db.ForeignKey('skill.id'), primary_key=True)
)

class Candidate(db.Model):
    __tablename__ = 'candidate'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # Optional for anonymous assessments
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    overall_score = db.Column(db.Float, nullable=False)
    assessment_answers = db.Column(JSON, nullable=True)
    expected_ctc = db.Column(db.Float, nullable=True)  # Expected CTC in LPA (Lakhs Per Annum)
    current_ctc = db.Column(db.Float, nullable=True)  # Current CTC in LPA
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    skill_scores = db.relationship('CandidateSkill', back_populates='candidate', cascade='all, delete-orphan')
    
    def to_dict(self):
        skills = {cs.skill.name: cs.score for cs in self.skill_scores}
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'skills': skills,
            'overall_score': self.overall_score,
            'assessment_answers': self.assessment_answers,
            'expected_ctc': self.expected_ctc,
            'current_ctc': self.current_ctc
        }

class Skill(db.Model):
    __tablename__ = 'skill'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    category = db.Column(db.String(50), nullable=True)  # Technical, Soft, Domain
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    candidate_skills = db.relationship('CandidateSkill', back_populates='skill')
    jobs = db.relationship('Job', secondary=job_skills, back_populates='required_skills')
    courses = db.relationship('Course', secondary=course_skills, back_populates='skills_covered')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category
        }

class CandidateSkill(db.Model):
    __tablename__ = 'candidate_skill'
    
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skill.id'), nullable=False)
    score = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    candidate = db.relationship('Candidate', back_populates='skill_scores')
    skill = db.relationship('Skill', back_populates='candidate_skills')
    
    __table_args__ = (db.UniqueConstraint('candidate_id', 'skill_id'),)

class Job(db.Model):
    __tablename__ = 'job'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=True)  # Optional for system jobs
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(200), nullable=False)  # Company name (for display)
    experience_years = db.Column(db.Integer, nullable=False)
    salary_range = db.Column(db.String(100), nullable=False)
    salary_min = db.Column(db.Float, nullable=True)  # Minimum salary in LPA
    salary_max = db.Column(db.Float, nullable=True)  # Maximum salary in LPA
    location = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    job_url = db.Column(db.String(500), nullable=True)  # URL to Indeed or original job posting
    source = db.Column(db.String(50), default='internal', nullable=False)  # 'internal' or 'indeed'
    indeed_job_key = db.Column(db.String(200), nullable=True)  # Indeed job key for tracking
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    required_skills = db.relationship('Skill', secondary=job_skills, back_populates='jobs')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'company': self.company,
            'required_skills': [skill.name for skill in self.required_skills],
            'experience_years': self.experience_years,
            'salary_range': self.salary_range,
            'salary_min': self.salary_min,
            'salary_max': self.salary_max,
            'location': self.location,
            'description': self.description,
            'job_url': self.job_url,
            'source': self.source
        }

class Course(db.Model):
    __tablename__ = 'course'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    provider = db.Column(db.String(200), nullable=False)
    duration = db.Column(db.String(50), nullable=False)
    level = db.Column(db.String(50), nullable=False)  # Beginner, Intermediate, Advanced
    format_type = db.Column(db.String(50), nullable=False)  # Online, Hybrid, On-site
    price = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    skills_covered = db.relationship('Skill', secondary=course_skills, back_populates='courses')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'provider': self.provider,
            'skills_covered': [skill.name for skill in self.skills_covered],
            'duration': self.duration,
            'level': self.level,
            'format': self.format_type,
            'price': self.price,
            'description': self.description
        }

class Assessment(db.Model):
    __tablename__ = 'assessment'
    
    id = db.Column(db.Integer, primary_key=True)
    skill_id = db.Column(db.Integer, db.ForeignKey('skill.id'), nullable=False)
    question = db.Column(db.Text, nullable=False)
    options = db.Column(ARRAY(db.String), nullable=False)  # Array of options
    correct_answer = db.Column(db.Integer, nullable=False)  # Index of correct answer
    points = db.Column(db.Integer, nullable=False, default=10)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    skill = db.relationship('Skill', backref='assessments')
    
    def to_dict(self):
        return {
            'id': self.id,
            'skill': self.skill.name,
            'question': self.question,
            'options': self.options,
            'correct': self.correct_answer,
            'points': self.points
        }

class MarketInsight(db.Model):
    __tablename__ = 'market_insight'
    
    id = db.Column(db.Integer, primary_key=True)
    insight_type = db.Column(db.String(50), nullable=False)  # trending_skills, trending_jobs, salary_benchmark, skill_demand
    name = db.Column(db.String(200), nullable=False)
    value = db.Column(db.String(200), nullable=True)  # For salary benchmarks
    score = db.Column(db.Integer, nullable=True)  # For skill demand scores
    rank = db.Column(db.Integer, nullable=True)  # For trending items
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'insight_type': self.insight_type,
            'name': self.name,
            'value': self.value,
            'score': self.score,
            'rank': self.rank
        }

class User(db.Model):
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    expected_ctc = db.Column(db.Float, nullable=True)  # Expected CTC in LPA
    current_ctc = db.Column(db.Float, nullable=True)  # Current CTC in LPA
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    candidates = db.relationship('Candidate', backref='user', lazy=True)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Company(db.Model):
    __tablename__ = 'company'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    company_name = db.Column(db.String(200), nullable=False)
    contact_person = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    website = db.Column(db.String(200), nullable=True)
    industry = db.Column(db.String(100), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    jobs = db.relationship('Job', backref='company_owner', lazy=True)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'company_name': self.company_name,
            'contact_person': self.contact_person,
            'phone': self.phone,
            'website': self.website,
            'industry': self.industry,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

