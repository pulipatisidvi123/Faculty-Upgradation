import os
from flask import Flask, jsonify
from backend.config import config_by_name
from backend.extensions import db, jwt, cors
from backend.routes import register_blueprints
from backend.services.gamification_service import init_default_rewards_and_badges

def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Ensure uploads directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['ML_MODEL_DIR'], exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, origins=app.config['CORS_ORIGINS'], supports_credentials=True)

    # Register all API routes
    register_blueprints(app)

    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({
            'status': 'healthy',
            'project': 'PRJ_131 - Faculty Upgradation Platform',
            'version': '1.0.0'
        }), 200

    @app.cli.command('init-db')
    def init_db_command():
        """Creates database tables and loads initial badges/rewards."""
        with app.app_context():
            db.create_all()
            init_default_rewards_and_badges()
            print("[Database] Tables created and default rewards initialized.")

    @app.cli.command('seed-db')
    def seed_db_command():
        """Seeds realistic demonstration data."""
        with app.app_context():
            from backend.seed import seed_database
            seed_database()

    @app.cli.command('train-ml')
    def train_ml_command():
        """Trains the ML model pipeline and generates evaluation report."""
        with app.app_context():
            from backend.ml.model_training import train_and_evaluate_models
            train_and_evaluate_models()

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        # Ensure database tables exist on startup
        try:
            db.create_all()
            init_default_rewards_and_badges()
        except Exception as e:
            print(f"[DB Init Warning]: {e}")
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
