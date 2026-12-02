from datetime import datetime
from typing import List, Dict
from backend.extensions import db
from backend.models.course import Course, CourseSkill
from backend.models.faculty import Faculty
from backend.models.skill import FacultySkill
from backend.models.capacity import TrainingRecord
from backend.models.gamification import Goal
from backend.models.recommendation import Recommendation
from backend.services.skill_gap_detector import detect_skill_gaps

def generate_personalized_recommendations(faculty_id: str) -> List[Dict]:
    """
    Synthesizes detected skill gaps, active development goals, and completed coursework
    to produce prioritized course recommendations with transparent explainability.
    """
    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()
    if not faculty:
        return []

    # 1. Identify completed course IDs to avoid duplicates
    completed_trainings = TrainingRecord.query.filter_by(
        faculty_id=faculty_id,
        completion_status='Completed'
    ).all()
    completed_course_ids = {t.course_id for t in completed_trainings if t.course_id is not None}
    completed_titles = {t.title.lower() for t in completed_trainings}

    # 2. Get prioritized skill gaps
    skill_gaps = detect_skill_gaps(faculty_id)
    gap_skill_ids = {g['skill_id']: g for g in skill_gaps}

    # 3. Get active goals
    goals = Goal.query.filter_by(faculty_id=faculty_id, status='In Progress').all()
    goal_text = " ".join([f"{g.title} {g.description or ''}" for g in goals]).lower()

    # 4. Fetch available courses
    all_courses = Course.query.all()
    recommendation_candidates = []

    for course in all_courses:
        # Skip if already completed and not an advanced version
        if course.id in completed_course_ids or course.title.lower() in completed_titles:
            continue

        base_score = 40.0
        reasons = []

        # Check course skill overlaps with detected faculty gaps
        course_skills = CourseSkill.query.filter_by(course_id=course.id).all()
        matched_gaps = []
        for cs in course_skills:
            if cs.skill_id in gap_skill_ids:
                matched_gaps.append((cs.skill.name, gap_skill_ids[cs.skill_id]))

        if matched_gaps:
            # Found matching skill gap!
            primary_skill_name, primary_gap = matched_gaps[0]
            if primary_gap['priority'] == 'HIGH PRIORITY':
                base_score += 40.0
            elif primary_gap['priority'] == 'MEDIUM PRIORITY':
                base_score += 25.0
            else:
                base_score += 15.0

            reasons.append(
                f"Directly addresses your detected {primary_gap['priority'].lower()} gap in {primary_skill_name} "
                f"(current proficiency: {primary_gap['current_level']}/100)."
            )

        # Check alignment with faculty research interests
        if faculty.research_interests and any(term.strip().lower() in course.title.lower() or term.strip().lower() in (course.description or '').lower()
                                              for term in faculty.research_interests.split(',')):
            base_score += 15.0
            reasons.append("Aligns with your declared research interests.")

        # Check alignment with active development goals
        if course.title.lower() in goal_text or course.category.lower() in goal_text:
            base_score += 15.0
            reasons.append("Supports your active semester development goal.")

        # Match difficulty with faculty experience
        if faculty.experience < 3.0 and course.level == 'Beginner':
            base_score += 10.0
        elif faculty.experience >= 5.0 and course.level in ['Intermediate', 'Advanced']:
            base_score += 10.0

        final_score = min(99.0, max(20.0, base_score))

        if not reasons:
            reasons.append(f"Recommended for professional development in {course.category}.")

        combined_reason = " ".join(reasons)

        recommendation_candidates.append({
            'course': course,
            'recommendation_score': round(final_score, 1),
            'reason': combined_reason
        })

    # Sort descending by recommendation score
    recommendation_candidates.sort(key=lambda x: x['recommendation_score'], reverse=True)

    # Persist or update recommendations in database
    results = []
    for cand in recommendation_candidates[:8]:  # Top 8 relevant recommendations
        course = cand['course']
        rec = Recommendation.query.filter_by(
            faculty_id=faculty_id,
            course_id=course.id
        ).first()

        if not rec:
            rec = Recommendation(
                faculty_id=faculty_id,
                course_id=course.id,
                recommendation_score=cand['recommendation_score'],
                reason=cand['reason'],
                status='Suggested',
                created_at=datetime.utcnow()
            )
            db.session.add(rec)
        else:
            rec.recommendation_score = cand['recommendation_score']
            rec.reason = cand['reason']
        results.append(rec)

    db.session.commit()
    return [r.to_dict() for r in results]
