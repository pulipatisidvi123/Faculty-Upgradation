from datetime import datetime
from backend.extensions import db

SKILL_CATEGORIES = [
    'Programming',
    'Artificial Intelligence',
    'Machine Learning',
    'Data Science',
    'Cloud Computing',
    'Cyber Security',
    'Research',
    'Teaching',
    'Academic Writing',
    'Communication',
    'Leadership',
    'Emerging Technologies'
]

def classify_skill_level(level: float) -> str:
    level = float(level)
    if level >= 90:
        return 'Expert'
    elif level >= 75:
        return 'Advanced'
    elif level >= 60:
        return 'Intermediate'
    elif level >= 40:
        return 'Basic'
    else:
        return 'Beginner'

class Skill(db.Model):
    __tablename__ = 'skills'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    category = db.Column(db.String(50), nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    faculty_skills = db.relationship('FacultySkill', backref='skill', lazy='dynamic', cascade='all, delete-orphan')
    course_skills = db.relationship('CourseSkill', backref='skill', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'description': self.description
        }

class FacultySkill(db.Model):
    __tablename__ = 'faculty_skills'

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.String(30), db.ForeignKey('faculty.faculty_id', ondelete='CASCADE'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    level = db.Column(db.Float, nullable=False, default=0.0)  # 0 to 100
    classification = db.Column(db.String(20), nullable=False, default='Beginner')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        db.UniqueConstraint('faculty_id', 'skill_id', name='uq_faculty_skill'),
    )

    def update_level(self, new_level: float):
        self.level = max(0.0, min(100.0, float(new_level)))
        self.classification = classify_skill_level(self.level)
        self.updated_at = datetime.utcnow()

    def to_dict(self):
        return {
            'id': self.id,
            'faculty_id': self.faculty_id,
            'skill_id': self.skill_id,
            'skill_name': self.skill.name if self.skill else None,
            'category': self.skill.category if self.skill else None,
            'level': round(self.level, 1),
            'classification': self.classification or classify_skill_level(self.level),
            'is_gap': self.level < 60.0,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

# Deferred import for CourseSkill relationship
from backend.models.course import CourseSkill
