from datetime import datetime
from backend.extensions import db

class AuditLog(db.Model):
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True, index=True)
    action = db.Column(db.String(100), nullable=False)  # LOGIN, LOGOUT, PROFILE_UPDATE, ASSESSMENT_SUBMISSION, etc.
    ip_address = db.Column(db.String(50), nullable=True)
    description = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.name if self.user else 'System',
            'user_email': self.user.email if self.user else None,
            'action': self.action,
            'ip_address': self.ip_address,
            'description': self.description,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }
