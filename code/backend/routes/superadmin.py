from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.extensions import db, hash_password
from backend.models.user import User
from backend.models.settings import SystemSetting
from backend.services.audit_service import log_audit

superadmin_bp = Blueprint('superadmin', __name__, url_prefix='/api/superadmin')

def require_superadmin(user_id: int):
    user = User.query.get(user_id)
    if not user or user.role != 'SUPER_ADMIN':
        return None
    return user

@superadmin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_all_users():
    user_id = int(get_jwt_identity())
    if not require_superadmin(user_id):
        return jsonify({'error': 'Super Admin authorization required'}), 403

    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify([u.to_dict() for u in users]), 200

@superadmin_bp.route('/admins', methods=['POST'])
@jwt_required()
def create_admin():
    user_id = int(get_jwt_identity())
    if not require_superadmin(user_id):
        return jsonify({'error': 'Super Admin authorization required'}), 403

    data = request.get_json() or {}
    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not name or not email or not password:
        return jsonify({'error': 'Name, email, and password are required'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'User email already exists'}), 409

    admin_user = User(
        name=name,
        email=email,
        password_hash=hash_password(password),
        role='ADMIN',
        is_active=True
    )
    db.session.add(admin_user)
    db.session.commit()

    log_audit(user_id, 'CREATE_ADMIN', f"Super Admin created new Administrator: {email}")
    return jsonify({'message': 'Administrator created successfully', 'user': admin_user.to_dict()}), 201

@superadmin_bp.route('/users/<int:id>/status', methods=['PUT'])
@jwt_required()
def toggle_user_status(id):
    user_id = int(get_jwt_identity())
    if not require_superadmin(user_id):
        return jsonify({'error': 'Super Admin authorization required'}), 403

    target_user = User.query.get(id)
    if not target_user:
        return jsonify({'error': 'User not found'}), 404

    data = request.get_json() or {}
    is_active = data.get('is_active')
    if is_active is None:
        target_user.is_active = not target_user.is_active
    else:
        target_user.is_active = bool(is_active)

    db.session.commit()
    status_str = "activated" if target_user.is_active else "deactivated"
    log_audit(user_id, 'USER_STATUS_CHANGE', f"User {target_user.email} {status_str}")

    return jsonify({
        'message': f"User account successfully {status_str}",
        'user': target_user.to_dict()
    }), 200

@superadmin_bp.route('/settings', methods=['GET', 'PUT'])
@jwt_required()
def manage_system_settings():
    user_id = int(get_jwt_identity())
    if not require_superadmin(user_id):
        return jsonify({'error': 'Super Admin authorization required'}), 403

    if request.method == 'PUT':
        data = request.get_json() or {}
        for k, v in data.items():
            SystemSetting.set_value(k, str(v))
        log_audit(user_id, 'SETTINGS_UPDATED', 'System settings updated')
        return jsonify({'message': 'System settings updated successfully'}), 200

    settings = SystemSetting.query.all()
    return jsonify({s.setting_key: s.setting_value for s in settings}), 200
