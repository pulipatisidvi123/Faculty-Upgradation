from datetime import datetime
from backend.extensions import db

class SystemSetting(db.Model):
    __tablename__ = 'system_settings'

    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(100), unique=True, nullable=False)
    setting_value = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    @classmethod
    def get_value(cls, key: str, default: str = None) -> str:
        record = cls.query.filter_by(setting_key=key).first()
        return record.setting_value if record else default

    @classmethod
    def set_value(cls, key: str, value: str, description: str = None):
        record = cls.query.filter_by(setting_key=key).first()
        if not record:
            record = cls(setting_key=key, setting_value=str(value), description=description)
            db.session.add(record)
        else:
            record.setting_value = str(value)
            if description:
                record.description = description
        db.session.commit()
        return record

    def to_dict(self):
        return {
            'setting_key': self.setting_key,
            'setting_value': self.setting_value,
            'description': self.description,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
