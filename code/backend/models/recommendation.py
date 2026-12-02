from datetime import datetime
from backend.extensions import db

class Recommendation(db.Model):
    __tablename__ = 'recommendations'

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.String(30), db.ForeignKey('faculty.faculty_id', ondelete='CASCADE'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False)
    recommendation_score = db.Column(db.Float, nullable=False, default=0.0)  # e.g., 0 - 100
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), default='Suggested', nullable=False)  # Suggested, Accepted, Completed, Dismissed
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'faculty_id': self.faculty_id,
            'course_id': self.course_id,
            'course': self.course.to_dict() if self.course else None,
            'recommendation_score': round(self.recommendation_score, 1),
            'reason': self.reason,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
