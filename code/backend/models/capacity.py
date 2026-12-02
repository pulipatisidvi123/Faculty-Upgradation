from datetime import datetime
from backend.extensions import db

class TrainingRecord(db.Model):
    __tablename__ = 'training_records'

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.String(30), db.ForeignKey('faculty.faculty_id', ondelete='CASCADE'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id', ondelete='SET NULL'), nullable=True)
    title = db.Column(db.String(200), nullable=False)
    provider = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False, default='FDP')  # FDP, Workshop, Certification, Conference, Online Course
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)
    duration_hours = db.Column(db.Float, default=10.0, nullable=False)
    completion_status = db.Column(db.String(30), default='In Progress', nullable=False)  # Enrolled, In Progress, Completed
    certificate_url = db.Column(db.String(255), nullable=True)
    score = db.Column(db.Float, default=0.0, nullable=False)  # 0 to 100
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'faculty_id': self.faculty_id,
            'course_id': self.course_id,
            'title': self.title,
            'provider': self.provider,
            'category': self.category,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'duration_hours': self.duration_hours,
            'completion_status': self.completion_status,
            'certificate_url': self.certificate_url,
            'score': self.score,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
