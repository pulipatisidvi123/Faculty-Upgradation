from datetime import datetime
from backend.extensions import db

class Course(db.Model):
    __tablename__ = 'courses'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    provider = db.Column(db.String(100), nullable=False)  # NPTEL, Coursera, edX, IEEE, University
    category = db.Column(db.String(50), nullable=False)  # Programming, AI, Cloud, Teaching, etc.
    level = db.Column(db.String(20), nullable=False, default='Beginner')  # Beginner, Intermediate, Advanced
    duration_hours = db.Column(db.Float, nullable=False, default=20.0)
    description = db.Column(db.Text, nullable=True)
    url = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    skills_covered = db.relationship('CourseSkill', backref='course', lazy='dynamic', cascade='all, delete-orphan')
    recommendations = db.relationship('Recommendation', backref='course', lazy='dynamic', cascade='all, delete-orphan')
    training_records = db.relationship('TrainingRecord', backref='course', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'provider': self.provider,
            'category': self.category,
            'level': self.level,
            'duration_hours': self.duration_hours,
            'description': self.description,
            'url': self.url,
            'skills': [cs.to_dict() for cs in self.skills_covered],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class CourseSkill(db.Model):
    __tablename__ = 'course_skills'

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    target_gain = db.Column(db.Float, default=20.0, nullable=False)  # estimated skill points gained

    def to_dict(self):
        return {
            'id': self.id,
            'course_id': self.course_id,
            'skill_id': self.skill_id,
            'skill_name': self.skill.name if self.skill else None,
            'target_gain': self.target_gain
        }
