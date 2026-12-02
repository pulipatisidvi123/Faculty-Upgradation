from datetime import datetime
from backend.extensions import db

def classify_performance_level(score: float) -> str:
    score = float(score)
    if score >= 90:
        return 'Excellent'
    elif score >= 75:
        return 'Very Good'
    elif score >= 60:
        return 'Good'
    elif score >= 40:
        return 'Needs Improvement'
    else:
        return 'Critical Improvement Needed'

class PerformanceWeights(db.Model):
    __tablename__ = 'performance_weights'

    id = db.Column(db.Integer, primary_key=True)
    teaching_weight = db.Column(db.Float, nullable=False, default=0.40)
    research_weight = db.Column(db.Float, nullable=False, default=0.30)
    training_weight = db.Column(db.Float, nullable=False, default=0.20)
    activity_weight = db.Column(db.Float, nullable=False, default=0.10)
    updated_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'teaching_weight': self.teaching_weight,
            'research_weight': self.research_weight,
            'training_weight': self.training_weight,
            'activity_weight': self.activity_weight,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class TeachingRecord(db.Model):
    __tablename__ = 'teaching_records'

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.String(30), db.ForeignKey('faculty.faculty_id', ondelete='CASCADE'), nullable=False)
    academic_year = db.Column(db.String(20), nullable=False)  # e.g., '2025-2026'
    semester = db.Column(db.String(10), nullable=False)  # 'Odd' or 'Even' / 'Sem 1', 'Sem 2'
    student_feedback = db.Column(db.Float, nullable=False, default=75.0)  # 0-100
    attendance = db.Column(db.Float, nullable=False, default=85.0)  # 0-100
    courses_handled = db.Column(db.Integer, nullable=False, default=2)  # count
    teaching_innovation = db.Column(db.Float, nullable=False, default=70.0)  # 0-100
    pass_percentage = db.Column(db.Float, nullable=False, default=80.0)  # 0-100
    learning_outcomes = db.Column(db.Float, nullable=False, default=75.0)  # 0-100
    calculated_teaching_score = db.Column(db.Float, nullable=False, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def calculate_score(self):
        # Normalized weighted components with None-safe fallbacks
        feedback_w = (self.student_feedback or 75.0) * 0.25
        attendance_w = (self.attendance or 85.0) * 0.15
        courses_w = min(100.0, (self.courses_handled or 2) * 25.0) * 0.15
        innovation_w = (self.teaching_innovation or 70.0) * 0.15
        pass_pct_w = (self.pass_percentage or 80.0) * 0.15
        outcomes_w = (self.learning_outcomes or 75.0) * 0.15
        self.calculated_teaching_score = round(feedback_w + attendance_w + courses_w + innovation_w + pass_pct_w + outcomes_w, 2)
        return self.calculated_teaching_score

    def to_dict(self):
        return {
            'id': self.id,
            'faculty_id': self.faculty_id,
            'academic_year': self.academic_year,
            'semester': self.semester,
            'student_feedback': self.student_feedback,
            'attendance': self.attendance,
            'courses_handled': self.courses_handled,
            'teaching_innovation': self.teaching_innovation,
            'pass_percentage': self.pass_percentage,
            'learning_outcomes': self.learning_outcomes,
            'calculated_teaching_score': self.calculated_teaching_score,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class ResearchRecord(db.Model):
    __tablename__ = 'research_records'

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.String(30), db.ForeignKey('faculty.faculty_id', ondelete='CASCADE'), nullable=False)
    academic_year = db.Column(db.String(20), nullable=False)
    publications = db.Column(db.Integer, default=0, nullable=False)
    journal_papers = db.Column(db.Integer, default=0, nullable=False)
    conference_papers = db.Column(db.Integer, default=0, nullable=False)
    citations = db.Column(db.Integer, default=0, nullable=False)
    patents = db.Column(db.Integer, default=0, nullable=False)
    research_projects = db.Column(db.Integer, default=0, nullable=False)
    books_chapters = db.Column(db.Integer, default=0, nullable=False)
    grants = db.Column(db.Float, default=0.0, nullable=False)  # in Lakhs INR or normalized
    calculated_research_score = db.Column(db.Float, nullable=False, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def calculate_score(self):
        # Normalized research metrics with None-safe fallbacks
        j_papers = self.journal_papers or 0
        c_papers = self.conference_papers or 0
        pubs = self.publications or 0
        cits = self.citations or 0
        pats = self.patents or 0
        r_projs = self.research_projects or 0
        b_chaps = self.books_chapters or 0
        grs = self.grants or 0.0

        pub_score = min(100.0, (j_papers * 20.0) + (c_papers * 10.0) + (pubs * 10.0))
        citation_score = min(100.0, cits * 5.0)
        patent_score = min(100.0, pats * 35.0)
        project_score = min(100.0, (r_projs * 25.0) + (b_chaps * 15.0) + (grs * 5.0))
        
        raw_score = (pub_score * 0.40) + (citation_score * 0.20) + (patent_score * 0.20) + (project_score * 0.20)
        self.calculated_research_score = round(min(100.0, raw_score), 2)
        return self.calculated_research_score

    def to_dict(self):
        return {
            'id': self.id,
            'faculty_id': self.faculty_id,
            'academic_year': self.academic_year,
            'publications': self.publications,
            'journal_papers': self.journal_papers,
            'conference_papers': self.conference_papers,
            'citations': self.citations,
            'patents': self.patents,
            'research_projects': self.research_projects,
            'books_chapters': self.books_chapters,
            'grants': self.grants,
            'calculated_research_score': self.calculated_research_score,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class ActivityRecord(db.Model):
    __tablename__ = 'activity_records'

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.String(30), db.ForeignKey('faculty.faculty_id', ondelete='CASCADE'), nullable=False)
    academic_year = db.Column(db.String(20), nullable=False)
    activity_type = db.Column(db.String(50), nullable=False)  # Department, Institutional, Club, Event, Committee, Outreach
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    role = db.Column(db.String(100), nullable=True)  # Convener, Member, Coordinator, Head
    hours_spent = db.Column(db.Float, default=0.0, nullable=False)
    score = db.Column(db.Float, default=0.0, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'faculty_id': self.faculty_id,
            'academic_year': self.academic_year,
            'activity_type': self.activity_type,
            'title': self.title,
            'description': self.description,
            'role': self.role,
            'hours_spent': self.hours_spent,
            'score': self.score,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Assessment(db.Model):
    __tablename__ = 'assessments'

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.String(30), db.ForeignKey('faculty.faculty_id', ondelete='CASCADE'), nullable=False)
    academic_year = db.Column(db.String(20), nullable=False)
    semester = db.Column(db.String(10), nullable=False)
    teaching_score = db.Column(db.Float, nullable=False, default=0.0)
    research_score = db.Column(db.Float, nullable=False, default=0.0)
    training_score = db.Column(db.Float, nullable=False, default=0.0)
    activity_score = db.Column(db.Float, nullable=False, default=0.0)
    overall_score = db.Column(db.Float, nullable=False, default=0.0)
    performance_level = db.Column(db.String(30), nullable=False, default='Needs Improvement')
    answers = db.Column(db.Text, nullable=True)
    assessed_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        import json
        parsed_answers = {}
        if self.answers:
            try:
                parsed_answers = json.loads(self.answers) if isinstance(self.answers, str) else self.answers
            except Exception:
                parsed_answers = {}
        return {
            'id': self.id,
            'faculty_id': self.faculty_id,
            'academic_year': self.academic_year,
            'semester': self.semester,
            'teaching_score': round(self.teaching_score, 2),
            'research_score': round(self.research_score, 2),
            'training_score': round(self.training_score, 2),
            'activity_score': round(self.activity_score, 2),
            'overall_score': round(self.overall_score, 2),
            'performance_level': self.performance_level or classify_performance_level(self.overall_score),
            'answers': parsed_answers,
            'assessed_at': self.assessed_at.isoformat() if self.assessed_at else None
        }

class AssessmentAttempt(db.Model):
    __tablename__ = 'assessment_attempts'

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.String(30), db.ForeignKey('faculty.faculty_id', ondelete='CASCADE'), nullable=False)
    track_code = db.Column(db.String(20), nullable=False, default='foundation')
    status = db.Column(db.String(20), nullable=False, default='IN_PROGRESS')  # 'IN_PROGRESS', 'COMPLETED'
    question_ids = db.Column(db.Text, nullable=False)  # JSON array of question IDs in stable order
    submitted_answers = db.Column(db.Text, default='{}')  # JSON dict of draft answers
    academic_year = db.Column(db.String(20), nullable=False, default='2025-2026')
    semester = db.Column(db.String(10), nullable=False, default='Odd')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    completed_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        import json
        q_ids = []
        answers = {}
        try:
            q_ids = json.loads(self.question_ids) if self.question_ids else []
        except Exception:
            q_ids = []
        try:
            answers = json.loads(self.submitted_answers) if self.submitted_answers else {}
        except Exception:
            answers = {}
        return {
            'attempt_id': self.id,
            'faculty_id': self.faculty_id,
            'track_code': self.track_code,
            'status': self.status,
            'question_ids': q_ids,
            'submitted_answers': answers,
            'academic_year': self.academic_year,
            'semester': self.semester,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }

class PerformanceHistory(db.Model):
    __tablename__ = 'performance_history'

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.String(30), db.ForeignKey('faculty.faculty_id', ondelete='CASCADE'), nullable=False)
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessments.id', ondelete='SET NULL'), nullable=True)
    period_label = db.Column(db.String(50), nullable=False)  # e.g., '2024-Sem1', '2024-Sem2'
    overall_score = db.Column(db.Float, nullable=False)
    teaching_score = db.Column(db.Float, nullable=False)
    research_score = db.Column(db.Float, nullable=False)
    training_score = db.Column(db.Float, nullable=False)
    activity_score = db.Column(db.Float, nullable=False)
    improvement_pct = db.Column(db.Float, nullable=False, default=0.0)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'faculty_id': self.faculty_id,
            'assessment_id': self.assessment_id,
            'period_label': self.period_label,
            'overall_score': round(self.overall_score, 2),
            'teaching_score': round(self.teaching_score, 2),
            'research_score': round(self.research_score, 2),
            'training_score': round(self.training_score, 2),
            'activity_score': round(self.activity_score, 2),
            'improvement_pct': round(self.improvement_pct, 2),
            'recorded_at': self.recorded_at.isoformat() if self.recorded_at else None
        }
