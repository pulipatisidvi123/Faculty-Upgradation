import pytest
import os
import sys

# Ensure backend package is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from backend.app import create_app
from backend.extensions import db, hash_password
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.department import Department
from backend.models.skill import Skill, FacultySkill
from backend.models.course import Course, CourseSkill
from backend.models.capacity import TrainingRecord
from backend.models.performance import TeachingRecord, ResearchRecord, PerformanceWeights
from backend.services.gamification_service import init_default_rewards_and_badges

@pytest.fixture(scope='session')
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        init_default_rewards_and_badges()
        yield app
        db.drop_all()

@pytest.fixture(scope='function')
def client(app):
    return app.test_client()

@pytest.fixture(scope='function')
def db_session(app):
    with app.app_context():
        # Clear tables before each test
        db.session.rollback()
        for table in reversed(db.metadata.sorted_tables):
            db.session.execute(table.delete())
        init_default_rewards_and_badges()
        
        # Add basic department
        dept = Department(name="Computer Science & Engineering", code="CSE")
        db.session.add(dept)
        
        # Add performance weights
        weights = PerformanceWeights(teaching_weight=0.40, research_weight=0.30, training_weight=0.20, activity_weight=0.10)
        db.session.add(weights)
        db.session.commit()
        
        yield db.session
