from datetime import datetime
from backend.extensions import db
from backend.models.gamification import Badge, FacultyBadge, Reward, FacultyReward, Goal
from backend.models.capacity import TrainingRecord
from backend.models.performance import ResearchRecord, Assessment, TeachingRecord
from backend.models.faculty import Faculty
from backend.models.settings import SystemSetting
from backend.services.audit_service import create_notification, log_audit

DEFAULT_REWARDS = {
    'course_completion': (50, 'Completed an approved training or upskilling course'),
    'certification': (100, 'Earned professional/academic certification'),
    'workshop': (30, 'Participated in technical workshop or symposium'),
    'research_publication': (100, 'Published research paper in indexed journal/conference'),
    'goal_completion': (75, 'Successfully achieved a professional development goal'),
    'performance_improvement': (100, 'Achieved significant positive growth in performance assessment')
}

def init_default_rewards_and_badges():
    """Initializes standard university badges and point rules if not already present."""
    for action, (pts, desc) in DEFAULT_REWARDS.items():
        if not Reward.query.filter_by(action_type=action).first():
            db.session.add(Reward(action_type=action, points=pts, description=desc, is_active=True))

    badges_data = [
        ('First Training', 'FIRST_TRAINING', 'Completed your first faculty development program', 'award', 'training_count', 1),
        ('Continuous Learner', 'CONTINUOUS_LEARNER', 'Completed 3 or more training programs', 'book-open', 'training_count', 3),
        ('Course Completion Master', 'COURSE_COMPLETION_MASTER', 'Completed 5 or more courses with distinction', 'check-circle', 'training_count', 5),
        ('Research Contributor', 'RESEARCH_CONTRIBUTOR', 'Published a peer-reviewed research paper', 'file-text', 'research_pub', 1),
        ('Research Milestone', 'RESEARCH_MILESTONE', 'Authored 3 or more indexed publications', 'feather', 'research_pub', 3),
        ('Excellent Teacher', 'EXCELLENT_TEACHER', 'Achieved high teaching performance rating (85+)', 'star', 'teaching_score', 85),
        ('Performance Champion', 'PERFORMANCE_CHAMPION', 'Attained an Overall Performance Score of 85+', 'trophy', 'overall_score', 85),
        ('Goal Achiever', 'GOAL_ACHIEVER', 'Successfully completed a professional development goal', 'target', 'goal_complete', 1),
        ('Skill Improver', 'SKILL_IMPROVER', 'Upgraded skill proficiency to Advanced tier (75+)', 'trending-up', 'skill_level', 75)
    ]

    for name, code, desc, icon, c_type, thresh in badges_data:
        if not Badge.query.filter_by(code=code).first():
            db.session.add(Badge(
                name=name,
                code=code,
                description=desc,
                icon=icon,
                criteria_type=c_type,
                criteria_threshold=thresh
            ))
    db.session.commit()

def award_points(faculty_id: str, action_type: str, custom_reason: str = None) -> int:
    reward_rule = Reward.query.filter_by(action_type=action_type, is_active=True).first()
    points = reward_rule.points if reward_rule else 50
    reason = custom_reason or (reward_rule.description if reward_rule else f"Awarded for {action_type}")

    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()
    if not faculty:
        return 0

    record = FacultyReward(
        faculty_id=faculty_id,
        reward_id=reward_rule.id if reward_rule else None,
        points_awarded=points,
        reason=reason,
        awarded_at=datetime.utcnow()
    )
    db.session.add(record)
    db.session.commit()

    create_notification(
        user_id=faculty.user_id,
        title="Points Awarded!",
        message=f"You earned +{points} points for: {reason}",
        notif_type="success",
        link="/faculty/achievements"
    )
    return points

def award_badge_if_eligible(faculty_id: str, badge_code: str):
    badge = Badge.query.filter_by(code=badge_code).first()
    if not badge:
        return False

    already_awarded = FacultyBadge.query.filter_by(faculty_id=faculty_id, badge_id=badge.id).first()
    if already_awarded:
        return False

    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()
    if not faculty:
        return False

    faculty_badge = FacultyBadge(
        faculty_id=faculty_id,
        badge_id=badge.id,
        awarded_at=datetime.utcnow()
    )
    db.session.add(faculty_badge)
    db.session.commit()

    create_notification(
        user_id=faculty.user_id,
        title="New Badge Unlocked!",
        message=f"Congratulations! You unlocked the '{badge.name}' badge: {badge.description}",
        notif_type="badge",
        link="/faculty/achievements"
    )
    log_audit(faculty.user_id, "BADGE_EARNED", f"Unlocked badge: {badge.name}")
    return True

def evaluate_all_faculty_badges(faculty_id: str):
    """
    Evaluates all potential badge conditions against current faculty records
    and automatically awards badges.
    """
    training_count = TrainingRecord.query.filter_by(faculty_id=faculty_id, completion_status='Completed').count()
    if training_count >= 1:
        award_badge_if_eligible(faculty_id, 'FIRST_TRAINING')
    if training_count >= 3:
        award_badge_if_eligible(faculty_id, 'CONTINUOUS_LEARNER')
    if training_count >= 5:
        award_badge_if_eligible(faculty_id, 'COURSE_COMPLETION_MASTER')

    research_records = ResearchRecord.query.filter_by(faculty_id=faculty_id).all()
    total_pubs = sum(r.publications + r.journal_papers + r.conference_papers for r in research_records)
    if total_pubs >= 1:
        award_badge_if_eligible(faculty_id, 'RESEARCH_CONTRIBUTOR')
    if total_pubs >= 3:
        award_badge_if_eligible(faculty_id, 'RESEARCH_MILESTONE')

    completed_goals = Goal.query.filter_by(faculty_id=faculty_id, status='Completed').count()
    if completed_goals >= 1:
        award_badge_if_eligible(faculty_id, 'GOAL_ACHIEVER')

    latest_assessment = Assessment.query.filter_by(faculty_id=faculty_id)\
        .order_by(Assessment.assessed_at.desc()).first()
    if latest_assessment:
        if latest_assessment.teaching_score >= 85.0:
            award_badge_if_eligible(faculty_id, 'EXCELLENT_TEACHER')
        if latest_assessment.overall_score >= 85.0:
            award_badge_if_eligible(faculty_id, 'PERFORMANCE_CHAMPION')

def get_leaderboard():
    """Returns top ranked faculty members with points, achievements, and training stats."""
    is_enabled = SystemSetting.get_value('leaderboard_enabled', 'true').lower() == 'true'
    if not is_enabled:
        return {'enabled': False, 'message': 'Faculty leaderboard is currently disabled by university administrator.'}

    faculty_list = Faculty.query.all()
    ranks = []
    for f in faculty_list:
        completed_trainings = TrainingRecord.query.filter_by(faculty_id=f.faculty_id, completion_status='Completed').count()
        badges_count = f.earned_badges.count()
        latest_assessment = Assessment.query.filter_by(faculty_id=f.faculty_id)\
            .order_by(Assessment.assessed_at.desc()).first()

        ranks.append({
            'faculty_id': f.faculty_id,
            'name': f.user.name if f.user else "Faculty",
            'department': f.department.name if f.department else "General",
            'designation': f.designation,
            'total_points': f.total_points,
            'badges_count': badges_count,
            'completed_trainings': completed_trainings,
            'performance_level': latest_assessment.performance_level if latest_assessment else "Not Assessed"
        })

    ranks.sort(key=lambda x: (x['total_points'], x['badges_count'], x['completed_trainings']), reverse=True)
    for idx, item in enumerate(ranks):
        item['rank'] = idx + 1

    return {'enabled': True, 'leaderboard': ranks}
