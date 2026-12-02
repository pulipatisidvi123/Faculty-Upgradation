from datetime import datetime
from flask import request
from backend.extensions import db
from backend.models.audit import AuditLog
from backend.models.notification import Notification

def log_audit(user_id: int, action: str, description: str = None):
    try:
        ip = None
        if request:
            ip = request.headers.get('X-Forwarded-For', request.remote_addr)
        
        audit = AuditLog(
            user_id=user_id,
            action=action,
            ip_address=ip,
            description=description,
            timestamp=datetime.utcnow()
        )
        db.session.add(audit)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"[AuditLog Error]: {e}")

def create_notification(user_id: int, title: str, message: str, notif_type: str = 'info', link: str = None):
    try:
        notif = Notification(
            user_id=user_id,
            title=title,
            message=message,
            type=notif_type,
            link=link,
            is_read=False,
            created_at=datetime.utcnow()
        )
        db.session.add(notif)
        db.session.commit()
        return notif
    except Exception as e:
        db.session.rollback()
        print(f"[Notification Error]: {e}")
        return None
