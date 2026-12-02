from datetime import datetime
from backend.extensions import db

class Faculty(db.Model):
    __tablename__ = 'faculty'

    faculty_id = db.Column(db.String(30), primary_key=True)  # e.g., FAC2024001
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=True)
    designation = db.Column(db.String(100), nullable=False, default='Assistant Professor')
    qualification = db.Column(db.String(150), nullable=True)  # e.g., Ph.D. in Computer Science
    experience = db.Column(db.Float, default=0.0, nullable=False)  # in years
    joining_date = db.Column(db.Date, nullable=True)
    research_interests = db.Column(db.Text, nullable=True)
    bio = db.Column(db.Text, nullable=True)
    profile_photo = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    skills = db.relationship('FacultySkill', backref='faculty', lazy='dynamic', cascade='all, delete-orphan')
    teaching_records = db.relationship('TeachingRecord', backref='faculty', lazy='dynamic', cascade='all, delete-orphan')
    research_records = db.relationship('ResearchRecord', backref='faculty', lazy='dynamic', cascade='all, delete-orphan')
    training_records = db.relationship('TrainingRecord', backref='faculty', lazy='dynamic', cascade='all, delete-orphan')
    activity_records = db.relationship('ActivityRecord', backref='faculty', lazy='dynamic', cascade='all, delete-orphan')
    assessments = db.relationship('Assessment', backref='faculty', lazy='dynamic', cascade='all, delete-orphan')
    performance_history = db.relationship('PerformanceHistory', backref='faculty', lazy='dynamic', cascade='all, delete-orphan')
    recommendations = db.relationship('Recommendation', backref='faculty', lazy='dynamic', cascade='all, delete-orphan')
    goals = db.relationship('Goal', backref='faculty', lazy='dynamic', cascade='all, delete-orphan')
    earned_badges = db.relationship('FacultyBadge', backref='faculty', lazy='dynamic', cascade='all, delete-orphan')
    rewards = db.relationship('FacultyReward', backref='faculty', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def total_points(self):
        return db.session.query(db.func.coalesce(db.func.sum(FacultyReward.points_awarded), 0))\
            .filter(FacultyReward.faculty_id == self.faculty_id).scalar()

    def to_dict(self, include_details=False):
        data = {
            'faculty_id': self.faculty_id,
            'user_id': self.user_id,
            'name': self.user.name if self.user else None,
            'email': self.user.email if self.user else None,
            'department_id': self.department_id,
            'department_name': self.department.name if self.department else None,
            'department_code': self.department.code if self.department else None,
            'designation': self.designation,
            'qualification': self.qualification,
            'experience': self.experience,
            'joining_date': self.joining_date.isoformat() if self.joining_date else None,
            'research_interests': self.research_interests,
            'bio': self.bio,
            'profile_photo': self.profile_photo,
            'total_points': self.total_points,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_details:
            latest_assessment = self.assessments.order_by(Assessment.assessed_at.desc()).first()
            data['latest_assessment'] = latest_assessment.to_dict() if latest_assessment else None
            data['badges_count'] = self.earned_badges.count()
            data['goals_count'] = self.goals.count()
        return data

# Deferred import for points calculation
from backend.models.gamification import FacultyReward
from backend.models.performance import Assessment
