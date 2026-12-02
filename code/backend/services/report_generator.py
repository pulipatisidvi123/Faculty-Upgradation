import io
import csv
from datetime import datetime
from backend.models.faculty import Faculty
from backend.models.performance import Assessment, PerformanceHistory
from backend.models.skill import FacultySkill
from backend.models.capacity import TrainingRecord
from backend.models.gamification import Goal, FacultyBadge
from backend.models.department import Department
from backend.services.skill_gap_detector import detect_skill_gaps

def generate_faculty_csv_report(faculty_id: str) -> str:
    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()
    if not faculty:
        raise ValueError("Faculty not found")

    output = io.StringIO()
    writer = csv.writer(output)

    # Header section
    writer.writerow(["FACULTY PERFORMANCE & DEVELOPMENT REPORT"])
    writer.writerow(["Generated At", datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")])
    writer.writerow([])
    writer.writerow(["PROFILE DETAILS"])
    writer.writerow(["Faculty ID", faculty.faculty_id])
    writer.writerow(["Name", faculty.user.name if faculty.user else "N/A"])
    writer.writerow(["Email", faculty.user.email if faculty.user else "N/A"])
    writer.writerow(["Department", faculty.department.name if faculty.department else "N/A"])
    writer.writerow(["Designation", faculty.designation])
    writer.writerow(["Qualification", faculty.qualification or "N/A"])
    writer.writerow(["Experience (Years)", faculty.experience])
    writer.writerow(["Total Development Points", faculty.total_points])
    writer.writerow([])

    # Latest Performance
    latest_assessment = Assessment.query.filter_by(faculty_id=faculty_id)\
        .order_by(Assessment.assessed_at.desc()).first()
    writer.writerow(["LATEST PERFORMANCE ASSESSMENT"])
    if latest_assessment:
        writer.writerow(["Academic Year", latest_assessment.academic_year])
        writer.writerow(["Semester", latest_assessment.semester])
        writer.writerow(["Overall Score", latest_assessment.overall_score])
        writer.writerow(["Performance Level", latest_assessment.performance_level])
        writer.writerow(["Teaching Score (40%)", latest_assessment.teaching_score])
        writer.writerow(["Research Score (30%)", latest_assessment.research_score])
        writer.writerow(["Training Score (20%)", latest_assessment.training_score])
        writer.writerow(["Activities Score (10%)", latest_assessment.activity_score])
    else:
        writer.writerow(["Status", "No assessments completed yet."])
    writer.writerow([])

    # Skill Gaps
    writer.writerow(["IDENTIFIED SKILL GAPS & INTERVENTIONS"])
    gaps = detect_skill_gaps(faculty_id)
    writer.writerow(["Skill Name", "Category", "Current Level", "Target", "Deficit", "Priority"])
    for g in gaps:
        writer.writerow([g['skill_name'], g['category'], g['current_level'], g['target_level'], g['deficit'], g['priority']])
    writer.writerow([])

    # Completed Training & Capacity Building
    writer.writerow(["CAPACITY BUILDING & TRAINING HISTORY"])
    trainings = TrainingRecord.query.filter_by(faculty_id=faculty_id).all()
    writer.writerow(["Title", "Provider", "Category", "Hours", "Status", "Score"])
    for t in trainings:
        writer.writerow([t.title, t.provider, t.category, t.duration_hours, t.completion_status, t.score])
    writer.writerow([])

    # Development Goals
    writer.writerow(["PROFESSIONAL DEVELOPMENT GOALS"])
    goals = Goal.query.filter_by(faculty_id=faculty_id).all()
    writer.writerow(["Title", "Category", "Deadline", "Progress (%)", "Status"])
    for goal in goals:
        writer.writerow([goal.title, goal.category, goal.deadline, goal.progress, goal.status])
    writer.writerow([])

    # Badges Earned
    writer.writerow(["ACHIEVEMENTS & BADGES"])
    badges = FacultyBadge.query.filter_by(faculty_id=faculty_id).all()
    writer.writerow(["Badge Name", "Description", "Awarded Date"])
    for b in badges:
        writer.writerow([b.badge.name, b.badge.description, b.awarded_at.strftime("%Y-%m-%d")])

    return output.getvalue()

def generate_admin_university_csv_report() -> str:
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["UNIVERSITY FACULTY PERFORMANCE & CAPACITY OVERVIEW"])
    writer.writerow(["Generated At", datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")])
    writer.writerow([])

    faculty_list = Faculty.query.all()
    writer.writerow(["FACULTY DIRECTORY & PERFORMANCE METRICS"])
    writer.writerow([
        "Faculty ID", "Name", "Department", "Designation", "Experience (Yrs)",
        "Overall Score", "Performance Level", "Teaching Score", "Research Score",
        "Training Score", "Activity Score", "Total Points", "Badges Earned"
    ])

    for f in faculty_list:
        latest = Assessment.query.filter_by(faculty_id=f.faculty_id)\
            .order_by(Assessment.assessed_at.desc()).first()
        writer.writerow([
            f.faculty_id,
            f.user.name if f.user else "N/A",
            f.department.name if f.department else "N/A",
            f.designation,
            f.experience,
            latest.overall_score if latest else "N/A",
            latest.performance_level if latest else "Not Assessed",
            latest.teaching_score if latest else "N/A",
            latest.research_score if latest else "N/A",
            latest.training_score if latest else "N/A",
            latest.activity_score if latest else "N/A",
            f.total_points,
            f.earned_badges.count()
        ])
    writer.writerow([])

    # Department Summary
    writer.writerow(["DEPARTMENT SUMMARY"])
    departments = Department.query.all()
    writer.writerow(["Department Name", "Faculty Count", "Avg Performance Score"])
    for dept in departments:
        f_in_dept = Faculty.query.filter_by(department_id=dept.id).all()
        scores = []
        for fac in f_in_dept:
            ass = Assessment.query.filter_by(faculty_id=fac.faculty_id)\
                .order_by(Assessment.assessed_at.desc()).first()
            if ass:
                scores.append(ass.overall_score)
        avg_s = round(sum(scores) / len(scores), 2) if scores else 0.0
        writer.writerow([dept.name, len(f_in_dept), avg_s])

    return output.getvalue()
