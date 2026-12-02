from flask import Blueprint, request, jsonify, Response
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.services.report_generator import generate_faculty_csv_report, generate_admin_university_csv_report
from backend.services.skill_gap_detector import detect_skill_gaps

reports_bp = Blueprint('reports', __name__, url_prefix='/api/reports')

@reports_bp.route('/faculty/<string:faculty_id>/csv', methods=['GET'])
@jwt_required()
def export_faculty_csv(faculty_id):
    csv_data = generate_faculty_csv_report(faculty_id)
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename=faculty_report_{faculty_id}.csv"}
    )

@reports_bp.route('/admin/overview-csv', methods=['GET'])
@jwt_required()
def export_admin_csv():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user or user.role not in ['ADMIN', 'SUPER_ADMIN']:
        return jsonify({'error': 'Unauthorized: Admin access required'}), 403

    csv_data = generate_admin_university_csv_report()
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=university_faculty_overview.csv"}
    )

@reports_bp.route('/faculty/<string:faculty_id>/summary', methods=['GET'])
@jwt_required()
def get_faculty_report_summary(faculty_id):
    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()
    if not faculty:
        return jsonify({'error': 'Faculty not found'}), 404

    from backend.models.performance import Assessment, PerformanceHistory
    latest_assessment = Assessment.query.filter_by(faculty_id=faculty_id).order_by(Assessment.assessed_at.desc()).first()
    history = PerformanceHistory.query.filter_by(faculty_id=faculty_id).order_by(PerformanceHistory.recorded_at.asc()).all()
    gaps = detect_skill_gaps(faculty_id)
    trainings = faculty.training_records.all()
    goals = faculty.goals.all()
    badges = faculty.earned_badges.all()

    return jsonify({
        'faculty': faculty.to_dict(include_details=True),
        'latest_assessment': latest_assessment.to_dict() if latest_assessment else None,
        'history': [h.to_dict() for h in history],
        'skill_gaps': gaps,
        'trainings': [t.to_dict() for t in trainings],
        'goals': [g.to_dict() for g in goals],
        'badges': [b.to_dict() for b in badges]
    }), 200
