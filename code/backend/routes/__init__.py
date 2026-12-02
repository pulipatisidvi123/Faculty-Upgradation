from backend.routes.auth import auth_bp
from backend.routes.faculty import faculty_bp
from backend.routes.performance import performance_bp
from backend.routes.skills import skills_bp
from backend.routes.capacity import capacity_bp
from backend.routes.recommendations import recommendations_bp
from backend.routes.goals import goals_bp
from backend.routes.achievements import achievements_bp
from backend.routes.notifications import notifications_bp
from backend.routes.admin import admin_bp
from backend.routes.superadmin import superadmin_bp
from backend.routes.reports import reports_bp
from backend.routes.feedback import feedback_bp
from backend.routes.ml import ml_bp

def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(faculty_bp)
    app.register_blueprint(performance_bp)
    app.register_blueprint(skills_bp)
    app.register_blueprint(capacity_bp)
    app.register_blueprint(recommendations_bp)
    app.register_blueprint(goals_bp)
    app.register_blueprint(achievements_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(superadmin_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(ml_bp)
