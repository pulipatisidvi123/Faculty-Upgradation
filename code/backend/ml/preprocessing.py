import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple

# Standard ML Features used in the Faculty Upgradation Model
FEATURE_COLUMNS = [
    'teaching_score',
    'research_score',
    'training_score',
    'activity_score',
    'avg_skill_level',
    'experience_years',
    'training_hours',
    'research_outputs',
    'student_feedback'
]

DEVELOPMENT_NEED_CATEGORIES = [
    'Comprehensive Upgradation Required',
    'Research & Publication Acceleration',
    'Pedagogical & Student Engagement Focus',
    'Advanced Industry & Tech Upskilling',
    'High Performer - Mentorship & Leadership'
]

def extract_features_from_dict(data: Dict[str, Any]) -> np.ndarray:
    """
    Extracts and normalizes features from a dictionary into a 2D numpy array for ML inference.
    """
    features = [
        float(data.get('teaching_score', 70.0)),
        float(data.get('research_score', 60.0)),
        float(data.get('training_score', 65.0)),
        float(data.get('activity_score', 60.0)),
        float(data.get('avg_skill_level', 65.0)),
        float(data.get('experience_years', 5.0)),
        float(data.get('training_hours', 20.0)),
        float(data.get('research_outputs', 3.0)),
        float(data.get('student_feedback', 75.0))
    ]
    return np.array(features).reshape(1, -1)

def extract_features_from_faculty(faculty, latest_assessment=None) -> Dict[str, float]:
    """
    Extracts current operational features for a Faculty ORM instance.
    """
    from backend.models.skill import FacultySkill
    from backend.models.capacity import TrainingRecord
    from backend.models.performance import ResearchRecord, TeachingRecord

    skills = FacultySkill.query.filter_by(faculty_id=faculty.faculty_id).all()
    avg_skill = sum(s.level for s in skills) / max(1, len(skills)) if skills else 60.0

    training_records = TrainingRecord.query.filter_by(faculty_id=faculty.faculty_id).all()
    total_training_hours = sum(t.duration_hours for t in training_records if t.completion_status == 'Completed')

    research_records = ResearchRecord.query.filter_by(faculty_id=faculty.faculty_id).all()
    total_research = sum((r.journal_papers + r.conference_papers + r.patents) for r in research_records)

    teaching_records = TeachingRecord.query.filter_by(faculty_id=faculty.faculty_id).all()
    avg_feedback = (sum(t.student_feedback for t in teaching_records) / len(teaching_records)) if teaching_records else 75.0

    t_score = latest_assessment.teaching_score if latest_assessment else 70.0
    r_score = latest_assessment.research_score if latest_assessment else 50.0
    tr_score = latest_assessment.training_score if latest_assessment else 60.0
    act_score = latest_assessment.activity_score if latest_assessment else 60.0

    return {
        'teaching_score': t_score,
        'research_score': r_score,
        'training_score': tr_score,
        'activity_score': act_score,
        'avg_skill_level': round(avg_skill, 1),
        'experience_years': float(faculty.experience or 0.0),
        'training_hours': round(total_training_hours, 1),
        'research_outputs': float(total_research),
        'student_feedback': round(avg_feedback, 1)
    }
