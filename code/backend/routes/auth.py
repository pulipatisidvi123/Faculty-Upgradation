from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from backend.extensions import db, hash_password, verify_password
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.department import Department
from backend.services.audit_service import log_audit, create_notification
from backend.services.gamification_service import init_default_rewards_and_badges

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    department_id = data.get('department_id')
    designation = data.get('designation', 'Assistant Professor')
    qualification = data.get('qualification', '')
    experience = float(data.get('experience', 0.0))

    if not name or not email or not password:
        return jsonify({'error': 'Name, email, and password are required'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email is already registered'}), 409

    # Generate unique faculty ID e.g., FAC2026xxxx
    import random
    faculty_id = f"FAC{random.randint(100000, 999999)}"
    while Faculty.query.filter_by(faculty_id=faculty_id).first():
        faculty_id = f"FAC{random.randint(100000, 999999)}"

    # If department_id is missing or department_code provided:
    if not department_id and 'department_code' in data:
        dept = Department.query.filter_by(code=data['department_code']).first()
        if dept:
            department_id = dept.id
    if not department_id:
        dept = Department.query.first()
        if dept:
            department_id = dept.id

    user = User(
        name=name,
        email=email,
        password_hash=hash_password(password),
        role='FACULTY',
        is_active=True
    )
    db.session.add(user)
    db.session.flush()

    faculty = Faculty(
        faculty_id=faculty_id,
        user_id=user.id,
        department_id=department_id,
        designation=designation,
        qualification=qualification,
        experience=experience
    )
    db.session.add(faculty)
    db.session.commit()

    log_audit(user.id, 'REGISTER', f"New faculty registered: {faculty_id}")
    create_notification(
        user_id=user.id,
        title="Welcome to Faculty Upgradation Platform",
        message="Welcome! Please complete your initial performance assessment to unlock your dashboard metrics and development insights.",
        notif_type="info",
        link="/faculty/performance"
    )

    access_token = create_access_token(identity=str(user.id))
    return jsonify({
        'message': 'Registration successful',
        'access_token': access_token,
        'user': user.to_dict(),
        'faculty': faculty.to_dict(),
        'assessment': None
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(password, user.password_hash):
        return jsonify({'error': 'Invalid email or password'}), 401

    if not user.is_active:
        return jsonify({'error': 'Your account has been deactivated. Please contact the administrator.'}), 403

    access_token = create_access_token(identity=str(user.id))
    log_audit(user.id, 'LOGIN', f"User logged in successfully with role {user.role}")

    faculty_data = user.faculty_profile.to_dict(include_details=True) if user.faculty_profile else None

    return jsonify({
        'message': 'Login successful',
        'access_token': access_token,
        'user': user.to_dict(),
        'faculty': faculty_data
    }), 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    faculty_data = user.faculty_profile.to_dict(include_details=True) if user.faculty_profile else None
    return jsonify({
        'user': user.to_dict(),
        'faculty': faculty_data
    }), 200

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    user_id = int(get_jwt_identity())
    log_audit(user_id, 'LOGOUT', 'User logged out')
    return jsonify({'message': 'Logged out successfully'}), 200
