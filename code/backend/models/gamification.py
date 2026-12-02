from datetime import datetime, date
from backend.extensions import db

class Goal(db.Model):
    __tablename__ = 'goals'

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.String(30), db.ForeignKey('faculty.faculty_id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(50), nullable=False, default='Teaching')  # Teaching, Research, Training, Academic
    goal_type = db.Column(db.String(30), nullable=False, default='Semester')  # Short-term, Semester, Annual
    target_metric = db.Column(db.String(100), nullable=True)  # e.g., "Publish 1 Scopus Paper", "Complete FDP"
    deadline = db.Column(db.Date, nullable=False)
    progress = db.Column(db.Float, nullable=False, default=0.0)  # 0 to 100
    status = db.Column(db.String(30), nullable=False, default='Not Started')  # Not Started, In Progress, Completed, Overdue
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    progress_logs = db.relationship('GoalProgress', backref='goal', lazy='dynamic', cascade='all, delete-orphan')

    def check_status(self):
        if self.progress >= 100.0:
            self.status = 'Completed'
        elif self.deadline and self.deadline < date.today() and self.progress < 100.0:
            self.status = 'Overdue'
        elif self.progress > 0.0:
            self.status = 'In Progress'
        else:
            self.status = 'Not Started'
        return self.status

    def to_dict(self):
        self.check_status()
        return {
            'id': self.id,
            'faculty_id': self.faculty_id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'goal_type': self.goal_type,
            'target_metric': self.target_metric,
            'deadline': self.deadline.isoformat() if self.deadline else None,
            'progress': round(self.progress, 1),
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

class GoalProgress(db.Model):
    __tablename__ = 'goal_progress'

    id = db.Column(db.Integer, primary_key=True)
    goal_id = db.Column(db.Integer, db.ForeignKey('goals.id', ondelete='CASCADE'), nullable=False)
    progress_increment = db.Column(db.Float, nullable=False)
    notes = db.Column(db.String(255), nullable=True)
    logged_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'goal_id': self.goal_id,
            'progress_increment': self.progress_increment,
            'notes': self.notes,
            'logged_at': self.logged_at.isoformat() if self.logged_at else None
        }

class Badge(db.Model):
    __tablename__ = 'badges'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    code = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=False)
    icon = db.Column(db.String(50), nullable=False, default='award')  # Lucide icon name or emoji
    criteria_type = db.Column(db.String(50), nullable=False)  # training_count, research_pub, score_level, goal_complete
    criteria_threshold = db.Column(db.Float, nullable=False, default=1.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    recipients = db.relationship('FacultyBadge', backref='badge', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'description': self.description,
            'icon': self.icon,
            'criteria_type': self.criteria_type,
            'criteria_threshold': self.criteria_threshold
        }

class FacultyBadge(db.Model):
    __tablename__ = 'faculty_badges'

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.String(30), db.ForeignKey('faculty.faculty_id', ondelete='CASCADE'), nullable=False)
    badge_id = db.Column(db.Integer, db.ForeignKey('badges.id', ondelete='CASCADE'), nullable=False)
    awarded_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        db.UniqueConstraint('faculty_id', 'badge_id', name='uq_faculty_badge'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'faculty_id': self.faculty_id,
            'badge_id': self.badge_id,
            'badge_name': self.badge.name if self.badge else None,
            'badge_code': self.badge.code if self.badge else None,
            'description': self.badge.description if self.badge else None,
            'icon': self.badge.icon if self.badge else 'award',
            'awarded_at': self.awarded_at.isoformat() if self.awarded_at else None
        }

class Reward(db.Model):
    __tablename__ = 'rewards'

    id = db.Column(db.Integer, primary_key=True)
    action_type = db.Column(db.String(50), unique=True, nullable=False)  # course_completion, certification, workshop, research_pub, goal_completion, performance_improvement
    points = db.Column(db.Integer, nullable=False, default=50)
    description = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'action_type': self.action_type,
            'points': self.points,
            'description': self.description,
            'is_active': self.is_active
        }

class FacultyReward(db.Model):
    __tablename__ = 'faculty_rewards'

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.String(30), db.ForeignKey('faculty.faculty_id', ondelete='CASCADE'), nullable=False)
    reward_id = db.Column(db.Integer, db.ForeignKey('rewards.id', ondelete='SET NULL'), nullable=True)
    points_awarded = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(255), nullable=False)
    awarded_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    reward_rule = db.relationship('Reward', backref='faculty_rewards')

    def to_dict(self):
        return {
            'id': self.id,
            'faculty_id': self.faculty_id,
            'reward_id': self.reward_id,
            'points_awarded': self.points_awarded,
            'reason': self.reason,
            'awarded_at': self.awarded_at.isoformat() if self.awarded_at else None
        }
