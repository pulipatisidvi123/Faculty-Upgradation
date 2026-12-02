from typing import List, Dict
from backend.models.skill import FacultySkill, Skill
from backend.models.gamification import Goal
from backend.models.performance import Assessment

HIGH_DEMAND_SKILLS = {
    'Artificial Intelligence', 'Machine Learning', 'Data Science',
    'Cloud Computing', 'Cyber Security', 'Research', 'Teaching'
}

def detect_skill_gaps(faculty_id: str) -> List[Dict]:
    faculty_skills = FacultySkill.query.filter_by(faculty_id=faculty_id).all()
    goals = Goal.query.filter_by(faculty_id=faculty_id, status='In Progress').all()
    latest_assessment = Assessment.query.filter_by(faculty_id=faculty_id)\
        .order_by(Assessment.assessed_at.desc()).first()

    # Extract goal titles and descriptions for semantic goal context
    goal_texts = " ".join([(g.title or "") + " " + (g.description or "") for g in goals]).lower()

    gaps = []
    
    for fs in faculty_skills:
        level = fs.level
        skill_name = fs.skill.name if fs.skill else "Unknown Skill"
        category = fs.skill.category if fs.skill else ""

        # A skill gap exists if the current proficiency is below 60 (Intermediate threshold)
        if level < 60.0:
            deficit = 60.0 - level
            priority_score = deficit

            # If skill belongs to high demand / emerging categories, boost priority
            if skill_name in HIGH_DEMAND_SKILLS or category in ['Artificial Intelligence', 'Machine Learning', 'Emerging Technologies']:
                priority_score += 25.0

            # If the faculty member has an active goal related to this skill, boost priority
            if skill_name.lower() in goal_texts or category.lower() in goal_texts:
                priority_score += 20.0

            # If research assessment is low (<60) and skill is Research/Academic Writing, boost priority
            if latest_assessment and latest_assessment.research_score < 60.0 and category in ['Research', 'Academic Writing']:
                priority_score += 25.0

            # If teaching assessment is low (<65) and skill is Teaching/Communication, boost priority
            if latest_assessment and latest_assessment.teaching_score < 65.0 and category in ['Teaching', 'Communication']:
                priority_score += 25.0

            # Determine Priority Tier
            if priority_score >= 60.0 or level <= 35.0:
                priority = 'HIGH PRIORITY'
            elif priority_score >= 35.0 or level < 50.0:
                priority = 'MEDIUM PRIORITY'
            else:
                priority = 'LOW PRIORITY'

            gaps.append({
                'skill_id': fs.skill_id,
                'skill_name': skill_name,
                'category': category,
                'current_level': round(level, 1),
                'target_level': 75.0,
                'deficit': round(75.0 - level, 1),
                'priority': priority,
                'priority_score': round(priority_score, 1),
                'rationale': f"Current level is {round(level, 1)}/100 (below competency benchmark). {priority} intervention required."
            })

    # Sort gaps: HIGH PRIORITY first, then by priority_score descending
    priority_order = {'HIGH PRIORITY': 0, 'MEDIUM PRIORITY': 1, 'LOW PRIORITY': 2}
    gaps.sort(key=lambda g: (priority_order.get(g['priority'], 3), -g['priority_score']))

    return gaps
